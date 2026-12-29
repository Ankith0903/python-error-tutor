import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


cases = load(ROOT / "data" / "final_test.jsonl")
results = load(ROOT / "results" / f"{sys.argv[1]}_final_test.jsonl")

for number, (case, result) in enumerate(zip(cases, results), start=1):
    print(f"===== {number}. {case['error']} | runs: {result['fix_runs']}")
    print(case["broken"])
    print("----- answer")
    print(result["answer"])