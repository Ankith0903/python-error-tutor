import json

from capture_errors import OUTPUT, run_code

# (expected error, broken code)
CASES = [
    ("TypeError", 'print(len(42))'),
    ("TypeError", 'def add(a, b):\n    return a + b\n\nprint(add(1))'),
    ("NameError", 'greet()\n\ndef greet():\n    print("hi")'),
    ("IndexError", 'queue = []\nqueue.pop()'),
    ("KeyError", 'stock = {"pen": 3}\nprint(stock["book"])'),
    ("ZeroDivisionError", 'marks = []\nprint(sum(marks) / len(marks))'),
    ("ValueError", 'age = int("twelve")\nprint(age)'),
    ("AttributeError", 'code = 5\nprint(code.upper())'),
    ("SyntaxError", 'def greet()\n    print("hi")'),
    ("IndentationError", 'x = 5\nif x > 2:\nprint(x)'),
    ("ModuleNotFoundError", 'import randomm\nprint(randomm.random())'),
    ("IndexError", 'word = "cat"\nprint(word[10])'),
    ("FileNotFoundError", 'with open("missing_notes.txt") as f:\n    print(f.read())'),
    ("UnboundLocalError", 'hits = 0\n\ndef add_hit():\n    hits += 1\n\nadd_hit()'),
]

records = []
for error, broken in CASES:
    status, traceback_text = run_code(broken)
    if status == 0 or error not in traceback_text:
        print("Rejected:", error, broken)
        continue
    question = f"Code:\n{broken}\n\nTraceback:\n{traceback_text}"
    records.append({"error": error, "broken": broken, "question": question})

path = OUTPUT.parent / "test.jsonl"
path.write_text("".join(json.dumps(r) + "\n" for r in records), encoding="utf-8")
print(f"Saved {len(records)} of {len(CASES)} test cases")