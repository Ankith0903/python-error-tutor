import json
from pathlib import Path

from scoring import extract_fix, fix_runs

RESULTS = Path(__file__).resolve().parent.parent / "results"

for name in ["original_plain", "original_prompted"]:
    path = RESULTS / f"{name}.jsonl"
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    for row in rows:
        row["fix_runs"] = fix_runs(extract_fix(row["answer"]))
    path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    print(f"{name}: fix runs {sum(r['fix_runs'] for r in rows)}/{len(rows)}")