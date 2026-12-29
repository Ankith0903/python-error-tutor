import re
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path


def extract_fix(answer):
    """Return the corrected code, looking after 'Fix:' when there is one."""
    after = answer.split("Fix:")[-1]
    for block in re.findall(r"```(?:python)?[ \t]*\n(.*?)```", after, re.DOTALL):
        code = textwrap.dedent(block).strip()
        is_error = code.startswith("Traceback") or re.match(r"\w+Error:", code)
        if code and not is_error:
            return code
    if "Fix:" in answer:  # our format: indented code without a code block
        match = re.match(r"[ \t]*\n(.*?)(?:\nTip:|\Z)", after, re.DOTALL)
        if match:
            return textwrap.dedent(match.group(1)).strip()
    return ""


def fix_runs(code):
    if not code:
        return False
    with tempfile.TemporaryDirectory() as folder:
        Path(folder, "app.py").write_text(code, encoding="utf-8")
        try:
            result = subprocess.run(
                [sys.executable, "app.py"], cwd=folder, timeout=10,
                stdin=subprocess.DEVNULL, capture_output=True)
        except subprocess.TimeoutExpired:
            return False
        return result.returncode == 0