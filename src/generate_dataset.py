import json
import random
import textwrap

from capture_errors import OUTPUT, run_code
from patterns import PATTERNS

random.seed(42)  # same dataset on every run
NAMES = ["total", "score", "price", "age", "count", "marks"]
LISTS = ["nums", "items", "values", "prices", "scores"]
WORDS = ["apple", "river", "python", "laptop", "mango",
         "cloud", "tiger", "music", "planet", "coffee"]


def fill(text, blanks):
    for blank, value in blanks.items():
        text = text.replace(blank, value)
    return text


records = []
seen = set()
for number, pattern in enumerate(PATTERNS):
    error = pattern[0]
    kept = 0
    for _ in range(40):
        blanks = {"VAR": random.choice(NAMES), "LIST": random.choice(LISTS),
                  "NUM": str(random.randint(2, 99)), "WORD": random.choice(WORDS)}
        broken, fixed, cause, tip = (fill(t, blanks) for t in pattern[1:])
        if broken in seen or kept == 20:
            continue
        seen.add(broken)

        status, traceback_text = run_code(broken)
        if status == 0 or error not in traceback_text or run_code(fixed)[0] != 0:
            print("Rejected pattern", number, error)
            break

        question = f"Code:\n{broken}\n\nTraceback:\n{traceback_text}"
        answer = (f"Error: {error}\nCause: {cause}\n"
                  f"Fix:\n{textwrap.indent(fixed, '    ')}\nTip: {tip}")
        records.append({"pattern": number, "messages": [
            {"role": "user", "content": question},
            {"role": "assistant", "content": answer}]})
        kept += 1
    print(f"Pattern {number} ({error}): {kept} examples")

path = OUTPUT.parent / "train.jsonl"
path.write_text("".join(json.dumps(r) + "\n" for r in records), encoding="utf-8")
print("Total saved:", len(records))