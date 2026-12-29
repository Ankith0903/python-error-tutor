import json

from capture_errors import OUTPUT, run_code

CASES = [
    ("TypeError", 'print("5" * "3")'),
    ("TypeError", 'nums = [1, 2]\nprint(nums["0"])'),
    ("TypeError", 'age = 20\nfor i in age:\n    print(i)'),
    ("NameError", 'for i in range(3):\n    total += i\nprint(total)'),
    ("NameError", 'print(pi * 2)'),
    ("IndexError", 'names = ["a"]\nfor i in range(3):\n    print(names[i])'),
    ("KeyError", 'ages = {"Ravi": 20}\nages.pop("Sita")'),
    ("ValueError", 'a, b = [1, 2, 3]'),
    ("ValueError", 'nums = [1, 2]\nnums.remove(5)'),
    ("AttributeError", 'name = "asha"\nname.push("!")'),
    ("AttributeError", 'items = None\nitems.append(1)'),
    ("SyntaxError", 'print("hello"'),
    ("SyntaxError", 'x = 3\nwhile x > 0\n    x -= 1'),
    ("ZeroDivisionError", 'print(10 % 0)'),
    ("IndentationError", 'x = 1\n    print(x)'),
    ("ModuleNotFoundError", 'import jsons\nprint(jsons.dumps({}))'),
]

records = []
for error, broken in CASES:
    status, traceback_text = run_code(broken)
    if status == 0 or error not in traceback_text:
        print("Rejected:", error, broken)
        continue
    question = f"Code:\n{broken}\n\nTraceback:\n{traceback_text}"
    records.append({"error": error, "broken": broken, "question": question})

path = OUTPUT.parent / "final_test.jsonl"
path.write_text("".join(json.dumps(r) + "\n" for r in records), encoding="utf-8")
print(f"Saved {len(records)} of {len(CASES)} final test cases")