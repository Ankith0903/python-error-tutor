"""Build data/train_v3.jsonl. Every example is run to check it really fails and its fix works."""
import json
import random
import subprocess
import sys
import tempfile
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
NAMES = ["total", "score", "price", "age", "count", "marks"]
LISTS = ["nums", "cart", "values", "prices", "scores"]
WORDS = ["apple", "river", "mango", "cloud", "tiger", "music", "planet", "coffee"]

# Each entry: (broken code, fixed code, cause, tip). VAR, LIST, NUM and WORD are blanks.
EXAMPLES = [
    # TypeError
    ('VAR = NUM\nprint("You have " + VAR)', 'VAR = NUM\nprint("You have " + str(VAR))',
     "'You have ' is text but VAR is the number NUM, and + cannot join them.", "Use str() to turn the number into text before joining."),
    ('VAR = "NUM"\nprint(VAR - 1)', 'VAR = "NUM"\nprint(int(VAR) - 1)',
     "VAR holds the text 'NUM', not a number, so you cannot subtract 1 from it.", "Convert with int() before doing maths."),
    ('a = "NUM"\nb = "4"\nprint(a * b)', 'a = "NUM"\nb = "4"\nprint(int(a) * int(b))',
     "Both a and b are text, and Python cannot multiply text by text.", "Convert both values with int() first."),
    ('LIST = [NUM, 8]\nprint(LIST["1"])', 'LIST = [NUM, 8]\nprint(LIST[1])',
     "'1' is text, but list positions must be whole numbers.", "Write list positions without quotes."),
    ('VAR = NUM\nfor x in VAR:\n    print(x)', 'VAR = NUM\nfor x in range(VAR):\n    print(x)',
     "VAR is the single number NUM, and a for loop needs a sequence.", "Use range(VAR) to repeat VAR times."),
    ('VAR = NUM\nif "1" < VAR:\n    print("big")', 'VAR = NUM\nif 1 < VAR:\n    print("big")',
     "You compared the text '1' with the number NUM.", "Compare numbers with numbers."),
    ('def area(w, h):\n    return w * h\n\nprint(area(NUM))', 'def area(w, h):\n    return w * h\n\nprint(area(NUM, 5))',
     "area() needs both w and h, but only NUM was passed.", "Pass one value for every parameter."),
    ('def hello():\n    print("WORD")\n\nhello("WORD")', 'def hello():\n    print("WORD")\n\nhello()',
     "hello() takes no arguments, but the call passes 'WORD'.", "Match the call to the function definition."),
    ('LIST = [NUM, 2]\nprint(LIST + 3)', 'LIST = [NUM, 2]\nprint(LIST + [3])',
     "You can only add a list to a list, and 3 is a number.", "Wrap the item in [] or use append()."),
    ('point = (NUM, 2)\npoint[0] = 5\nprint(point)', 'point = [NUM, 2]\npoint[0] = 5\nprint(point)',
     "point is a tuple, and tuples cannot be changed.", "Use a list when values need to change."),
    ('VAR = None\nprint(VAR + NUM)', 'VAR = 0\nprint(VAR + NUM)',
     "VAR is None, which means no value, so it cannot be added to NUM.", "Give variables a real starting value."),
    ('def twice(x):\n    print(x * 2)\n\nVAR = twice(NUM) + 1\nprint(VAR)', 'def twice(x):\n    return x * 2\n\nVAR = twice(NUM) + 1\nprint(VAR)',
     "twice() prints but returns nothing, so you are adding 1 to None.", "Use return to send a value back."),
    ('VAR = NUM\nprint(VAR())', 'VAR = NUM\nprint(VAR)',
     "The () after VAR tries to call a number as if it were a function.", "Use () only after function names."),
    ('LIST = [NUM, 4]\nprint(sum(LIST, "0"))', 'LIST = [NUM, 4]\nprint(sum(LIST))',
     "sum() was given the text '0' as its starting value.", "sum() of numbers needs no start value."),
    # NameError
    ('for n in range(NUM):\n    VAR += n\nprint(VAR)', 'VAR = 0\nfor n in range(NUM):\n    VAR += n\nprint(VAR)',
     "VAR += n needs an existing VAR, but it was never created before the loop.", "Set the starting value before the loop."),
    ('VAR = NUM\nprint(VARs)', 'VAR = NUM\nprint(VAR)',
     "You wrote VARs, but the variable is called VAR.", "Check the spelling of variable names."),
    ('Total = NUM\nprint(total)', 'Total = NUM\nprint(Total)',
     "Python is case-sensitive, so total is not the same name as Total.", "Keep the same capital and small letters."),
    ('print(sqrt(NUM))', 'from math import sqrt\nprint(sqrt(NUM))',
     "sqrt lives in the math module and was not imported.", "Import a function before using it."),
    ('VAR = random.randint(1, NUM)\nprint(VAR)', 'import random\nVAR = random.randint(1, NUM)\nprint(VAR)',
     "The code uses random without importing it.", "Put import lines at the top."),
    ('VAR = [WORD]\nprint(VAR)', 'VAR = ["WORD"]\nprint(VAR)',
     "WORD has no quotes, so Python looks for a variable with that name.", "Put quotes around text."),
    ('def f():\n    inner = NUM\n\nf()\nprint(inner)', 'def f():\n    inner = NUM\n    return inner\n\nprint(f())',
     "inner exists only inside f(), so code outside cannot see it.", "Return values you need outside a function."),
    ('VAR = true\nprint(VAR)', 'VAR = True\nprint(VAR)',
     "Python spells it True with a capital T.", "Write True, False and None with capitals."),
    # IndexError, KeyError
    ('LIST = [NUM, 7, 9]\nfor i in range(len(LIST) + 1):\n    print(LIST[i])', 'LIST = [NUM, 7, 9]\nfor item in LIST:\n    print(item)',
     "The loop runs one step too far: the last position in LIST is 2.", "Loop over the items directly."),
    ('LIST = ["WORD"]\nprint(LIST[1])', 'LIST = ["WORD"]\nprint(LIST[0])',
     "LIST has one item at position 0, so position 1 does not exist.", "Positions start at 0."),
    ('LIST = []\nlast = LIST[-1]\nprint(last)', 'LIST = []\nlast = LIST[-1] if LIST else None\nprint(last)',
     "LIST is empty, so there is no last item.", "Check that the list has items first."),
    ('VAR = "WORD"\nprint(VAR[20])', 'VAR = "WORD"\nprint(VAR[-1])',
     "'WORD' is shorter than 21 characters, so position 20 does not exist.", "Positions must be less than len() of the text."),
    ('stock = {"WORD": NUM}\nprint(stock["WORDs"])', 'stock = {"WORD": NUM}\nprint(stock["WORD"])',
     "The key is 'WORD', but the code asks for 'WORDs'.", "Keys must match exactly."),
    ('stock = {"WORD": NUM}\ndel stock["pen"]\nprint(stock)', 'stock = {"WORD": NUM}\nstock.pop("pen", None)\nprint(stock)',
     "There is no key 'pen' to delete.", "pop(key, None) removes a key only if it exists."),
    ('data = {1: "WORD"}\nprint(data["1"])', 'data = {1: "WORD"}\nprint(data[1])',
     "The key is the number 1, but the code uses the text '1'.", "Use the same type as the stored key."),
    ('counts = {}\ncounts["WORD"] += 1\nprint(counts)', 'counts = {}\ncounts["WORD"] = counts.get("WORD", 0) + 1\nprint(counts)',
     "+= needs an existing value, and 'WORD' is not in counts yet.", "Use get() with a starting value of 0."),
    # ValueError
    ('VAR = int("WORD")\nprint(VAR)', 'text = "WORD"\nVAR = int(text) if text.isdigit() else 0\nprint(VAR)',
     "'WORD' contains no digits, so int() cannot turn it into a number.", "Check with isdigit() first."),
    ('VAR = float("NUM,5")\nprint(VAR)', 'VAR = float("NUM,5".replace(",", "."))\nprint(VAR)',
     "float() needs a dot for decimals, but the text uses a comma.", "Replace commas before converting."),
    ('x, y, z = [NUM, 2]\nprint(x)', 'x, y = [NUM, 2]\nprint(x)',
     "Three names are waiting for values, but the list has only two.", "Match the number of names to the items."),
    ('x, y = "WORD"\nprint(x)', 'x = "WORD"\nprint(x)',
     "Unpacking splits 'WORD' into single letters, which is more than two.", "Use one name to keep the whole text."),
    ('LIST = [NUM, 2]\nLIST.remove(100)\nprint(LIST)', 'LIST = [NUM, 2]\nif 100 in LIST:\n    LIST.remove(100)\nprint(LIST)',
     "100 is not in LIST, so remove() has nothing to remove.", "Check with in before removing."),
    ('LIST = ["WORD"]\nprint(LIST.index("pen"))', 'LIST = ["WORD"]\nprint(LIST.index("pen") if "pen" in LIST else -1)',
     "'pen' is not in LIST, so it has no position.", "Check with in before index()."),
    ('print(max([]))', 'print(max([], default=0))',
     "max() of an empty list has no largest item to return.", "Give max() a default value."),
    # AttributeError
    ('VAR = "WORD"\nVAR.append("s")\nprint(VAR)', 'VAR = "WORD"\nVAR += "s"\nprint(VAR)',
     "Text has no append() method; append() belongs to lists.", "Add text to text with +=."),
    ('LIST = (NUM, 2)\nLIST.append(3)\nprint(LIST)', 'LIST = [NUM, 2]\nLIST.append(3)\nprint(LIST)',
     "LIST is a tuple, and tuples have no append().", "Use a list if you need to add items."),
    ('LIST = [NUM, 2]\nLIST = LIST.append(3)\nLIST.append(4)\nprint(LIST)', 'LIST = [NUM, 2]\nLIST.append(3)\nLIST.append(4)\nprint(LIST)',
     "append() returns None, so reassigning LIST replaced your list with None.", "Call append() without assigning the result."),
    ('VAR = None\nprint(VAR.upper())', 'VAR = "WORD"\nprint(VAR.upper())',
     "VAR is None, and None has no upper() method.", "Give VAR a text value first."),
    ('VAR = "WORD"\nprint(VAR.size())', 'VAR = "WORD"\nprint(len(VAR))',
     "Text has no size() method.", "Use len() to get a length."),
    ('import math\nprint(math.squareroot(NUM))', 'import math\nprint(math.sqrt(NUM))',
     "The math module calls this function sqrt, not squareroot.", "Check the exact function name."),
    ('data = {"WORD": NUM}\nfor k, v in data.item():\n    print(k, v)', 'data = {"WORD": NUM}\nfor k, v in data.items():\n    print(k, v)',
     "The dictionary method is items(), not item().", "Check method spellings."),
    # SyntaxError, IndentationError
    ('print(len("WORD")', 'print(len("WORD"))',
     "There are two opening brackets but only one closing bracket.", "Count that every ( has a )."),
    ('LIST = [NUM, 2\nprint(LIST)', 'LIST = [NUM, 2]\nprint(LIST)',
     "The list is opened with [ but never closed.", "Close every [ with ]."),
    ('for i in range(NUM)\n    print(i)', 'for i in range(NUM):\n    print(i)',
     "The for line needs a colon at the end.", "End for lines with a colon."),
    ('VAR = NUM\nif VAR > 1:\n    print("big")\nelse\n    print("small")', 'VAR = NUM\nif VAR > 1:\n    print("big")\nelse:\n    print("small")',
     "else is missing its colon.", "else also ends with a colon."),
    ("print('WORD)", "print('WORD')",
     "The text starts with a quote but the closing quote is missing.", "Close every quote you open."),
    ('VAR = NUM\nVAR++\nprint(VAR)', 'VAR = NUM\nVAR += 1\nprint(VAR)',
     "Python has no ++ operator.", "Use += 1 to add one."),
    ('2VAR = NUM\nprint(2VAR)', 'VAR2 = NUM\nprint(VAR2)',
     "A variable name cannot start with a digit.", "Start names with a letter or underscore."),
    ('def f(x):\nreturn x\n\nprint(f(NUM))', 'def f(x):\n    return x\n\nprint(f(NUM))',
     "The return line must be indented to belong to f().", "Indent function bodies by 4 spaces."),
    ('VAR = NUM\n  print(VAR)', 'VAR = NUM\nprint(VAR)',
     "The print line is indented although no block starts above it.", "Indent only after a line ending in a colon."),
    ('for i in range(NUM):\n    x = i\n      print(x)', 'for i in range(NUM):\n    x = i\n    print(x)',
     "Lines in the same block have different indentation.", "Keep one indentation level per block."),
    # Other errors
    ('VAR = NUM\nprint(VAR / (VAR - VAR))', 'VAR = NUM\nd = VAR - VAR\nprint(VAR / d if d else 0)',
     "VAR - VAR equals 0, and nothing can be divided by 0.", "Check the divisor first."),
    ('LIST = []\nprint(NUM // len(LIST))', 'LIST = []\nprint(NUM // len(LIST) if LIST else 0)',
     "LIST is empty, so len(LIST) is 0 and you are dividing by it.", "Handle the empty list separately."),
    ('import maths\nprint(maths.floor(NUM))', 'import math\nprint(math.floor(NUM))',
     "No module is called maths; the standard one is math.", "Check module names."),
    ('import randoms\nprint(randoms.choice([NUM]))', 'import random\nprint(random.choice([NUM]))',
     "No module is called randoms; the standard one is random.", "Check module names."),
    ('f = open("WORD.csv")\nprint(f.read())', 'from pathlib import Path\np = Path("WORD.csv")\nprint(p.read_text() if p.exists() else "File not found")',
     "WORD.csv does not exist in the folder the program runs from.", "Check that a file exists before reading it."),
    ('VAR = NUM\n\ndef reset():\n    print(VAR)\n    VAR = 0\n\nreset()', 'VAR = NUM\n\ndef reset():\n    global VAR\n    print(VAR)\n    VAR = 0\n\nreset()',
     "Assigning VAR inside reset() makes it local, so print reads it before it has a value.", "Declare global, or pass VAR in as a parameter."),
]


def run_code(code):
    """Run code in a temporary folder. Return (exit code, traceback text)."""
    with tempfile.TemporaryDirectory() as folder:
        script = Path(folder) / "app.py"
        script.write_text(code, encoding="utf-8")
        result = subprocess.run([sys.executable, str(script)], cwd=folder, timeout=10,
                                stdin=subprocess.DEVNULL, capture_output=True, text=True)
        return result.returncode, result.stderr.replace(str(script), "app.py").strip()


def fill(text, blanks):
    for blank, value in blanks.items():
        text = text.replace(blank, value)
    return text


def main():
    random.seed(42)
    records, rejected = [], []
    for number, example in enumerate(EXAMPLES):
        seen = set()
        for _ in range(12):
            blanks = {"VAR": random.choice(NAMES), "LIST": random.choice(LISTS),
                      "NUM": str(random.randint(2, 99)), "WORD": random.choice(WORDS)}
            broken, fixed, cause, tip = (fill(t, blanks) for t in example)
            if broken in seen or len(seen) == 4:
                continue
            seen.add(broken)
            status, trace = run_code(broken)
            fixed_status, fixed_trace = run_code(fixed)
            if status == 0 or fixed_status != 0:
                rejected.append((number, broken, status, fixed_trace[-200:]))
                break
            error = trace.splitlines()[-1].split(":")[0]
            question = f"Code:\n{broken}\n\nTraceback:\n{trace}"
            answer = (f"Error: {error}\nCause: {cause}\n"
                      f"Fix:\n```python\n{fixed}\n```\nTip: {tip}")
            records.append({"messages": [{"role": "user", "content": question},
                                         {"role": "assistant", "content": answer}]})
    for item in rejected:
        print("Rejected:", item)
    DATA.mkdir(exist_ok=True)
    (DATA / "train_v3.jsonl").write_text("".join(json.dumps(r) + "\n" for r in records), encoding="utf-8")
    print(f"Distinct examples: {len(EXAMPLES) - len(rejected)}  Total saved: {len(records)}")


if __name__ == "__main__":
    main()
