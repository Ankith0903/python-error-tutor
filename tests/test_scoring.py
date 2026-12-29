"""Checks on the scorer: finding the fix in an answer, and running it.

Run from the project folder:  python -m unittest discover tests -v
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from scoring import extract_fix, fix_runs  # noqa: E402

FORMATTED = (
    "Error: IndexError\n"
    "Cause: The list has two items.\n"
    "Fix:\n"
    "```python\n"
    'names = ["Ana", "Ben"]\n'
    "print(names[1])\n"
    "```\n"
    "Tip: Check the length first."
)


class ExtractFixTests(unittest.TestCase):
    def test_reads_code_block_after_fix(self):
        self.assertEqual(extract_fix(FORMATTED), 'names = ["Ana", "Ben"]\nprint(names[1])')

    def test_skips_traceback_block(self):
        answer = (
            "Error: IndexError\nCause: x\nFix:\n"
            "```\nTraceback (most recent call last):\nIndexError: list index out of range\n```\n"
            "```python\nprint(2)\n```\nTip: y")
        self.assertEqual(extract_fix(answer), "print(2)")

    def test_reads_indented_fix_without_code_block(self):
        answer = (
            "Error: IndexError\nCause: x\nFix:\n"
            "    names = ['a']\n    print(names[0])\nTip: y")
        self.assertEqual(extract_fix(answer), "names = ['a']\nprint(names[0])")

    def test_returns_empty_when_no_fix(self):
        self.assertEqual(extract_fix("Error: IndexError\nCause: nothing to fix."), "")


class FixRunsTests(unittest.TestCase):
    def test_working_code_passes(self):
        self.assertTrue(fix_runs("print(1)"))

    def test_failing_code_fails(self):
        self.assertFalse(fix_runs("raise ValueError('x')"))

    def test_empty_code_fails(self):
        self.assertFalse(fix_runs(""))

    def test_stdin_is_closed(self):
        self.assertFalse(fix_runs("value = input()"))

    def test_endless_loop_times_out(self):
        self.assertFalse(fix_runs("while True:\n    pass"))


if __name__ == "__main__":
    unittest.main()
