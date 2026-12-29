"""Build data/final2.jsonl. Do not evaluate on it until the best model is chosen."""
import json

from build_v3 import DATA, run_code

CASES = [
    'year = 2026\nprint("Year: " + year)',
    'width = "6"\nheight = 3\nprint(width / height)',
    'def greet(name):\n    print("Hi " + name)\n\ngreet()',
    'result = 0\nfor n in [1, 2, 3]:\n    result += n\nprint(reslt)',
    'print(datetime.date.today())',
    'days = ["Mon", "Tue"]\nprint(days[2])',
    'capitals = {"India": "Delhi"}\nprint(capitals["india"])',
    'n = int("3.9")\nprint(n)',
    'first, second = [10]\nprint(first)',
    'team = "red,blue"\nteam.add("green")',
    'numbers = [3, 1, 2]\nnumbers = numbers.sort()\nprint(numbers.count(1))',
    'if 5 > 2\n    print("yes")',
    'colors = ["red", "green"\nprint(colors)',
    'def cube(x):\nreturn x ** 3\n\nprint(cube(2))',
    'students = 0\nprint(100 / students)',
    'import tme\ntme.sleep(1)',
    'with open("report.txt") as f:\n    print(f.read())',
    'visits = 5\n\ndef visit():\n    visits = visits + 1\n\nvisit()\nprint(visits)',
    'price = 50\nfor p in price:\n    print(p)',
    'message = "hello"\nmessage[0] = "H"\nprint(message)',
]


def main():
    records = []
    for broken in CASES:
        status, trace = run_code(broken)
        if status == 0:
            print("Rejected:", broken)
            continue
        error = trace.splitlines()[-1].split(":")[0]
        question = f"Code:\n{broken}\n\nTraceback:\n{trace}"
        records.append({"error": error, "broken": broken, "question": question})
    (DATA / "final2.jsonl").write_text("".join(json.dumps(r) + "\n" for r in records), encoding="utf-8")
    print(f"Saved {len(records)} of {len(CASES)} final cases")


if __name__ == "__main__":
    main()
