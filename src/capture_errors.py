import json
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

OUTPUT = Path(__file__).resolve().parent.parent / "data" / "examples.jsonl"

EXAMPLES = [
    {
        "broken": 'total = 50\nprint("Total: " + total)',
        "fixed": 'total = 50\nprint("Total: " + str(total))',
        "error": "TypeError",
        "cause": "You tried to join text and a number with +. Python does not convert the number automatically.",
        "tip": "Use an f-string to mix text and values.",
    },
    {
        "broken": 'score = 10\nprint(scroe)',
        "fixed": 'score = 10\nprint(score)',
        "error": "NameError",
        "cause": "You used a name that does not exist, because it is misspelled.",
        "tip": "Check that variable names are spelled the same everywhere.",
    },
    {
        "broken": 'nums = [1, 2, 3]\nprint(nums[3])',
        "fixed": 'nums = [1, 2, 3]\nprint(nums[2])',
        "error": "IndexError",
        "cause": "The list has 3 items at positions 0, 1 and 2, so position 3 does not exist.",
        "tip": "Use nums[-1] to get the last item.",
    },
]


def run_code(code):
    """Run code in a temporary file. Return (exit code, error text)."""
    with tempfile.TemporaryDirectory() as folder:
        script = Path(folder) / "app.py"
        script.write_text(code, encoding="utf-8")
        result = subprocess.run(
            [sys.executable, str(script)],
            capture_output=True, text=True, timeout=10,
        )
        # Hide the full path, which contains your Windows username
        return result.returncode, result.stderr.replace(str(script), "app.py").strip()


saved = 0
with OUTPUT.open("w", encoding="utf-8") as file:
    for ex in EXAMPLES:
        broken_status, traceback_text = run_code(ex["broken"])
        fixed_status, _ = run_code(ex["fixed"])

        if broken_status == 0 or ex["error"] not in traceback_text or fixed_status != 0:
            print("Rejected:", ex["error"])
            continue

        question = f"Code:\n{ex['broken']}\n\nTraceback:\n{traceback_text}"
        answer = (
            f"Error: {ex['error']}\n"
            f"Cause: {ex['cause']}\n"
            f"Fix:\n{textwrap.indent(ex['fixed'], '    ')}\n"
            f"Tip: {ex['tip']}"
        )
        record = {"messages": [
            {"role": "user", "content": question},
            {"role": "assistant", "content": answer},
        ]}
        file.write(json.dumps(record) + "\n")
        saved += 1

print(f"Saved {saved} of {len(EXAMPLES)} examples to data/examples.jsonl")