import json
import sys
from pathlib import Path

name = sys.argv[1]  # for example: original_prompted
path = Path(__file__).resolve().parent.parent / "results" / f"{name}.jsonl"
results = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]

failed = [r for r in results if not r["fix_runs"]]
for r in failed:
    print("=" * 60)
    print("Expected error:", r["error"])
    print(r["answer"])