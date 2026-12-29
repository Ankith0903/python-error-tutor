"""Checks on the tutor's question builder (no GPU needed for these).

Run from the project folder:  python -m unittest discover tests -v
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "app"))

from tutor import make_question  # noqa: E402


class MakeQuestionTests(unittest.TestCase):
    def test_layout_matches_training_data(self):
        question = make_question("x = 1\nprint(y)", "NameError: name 'y' is not defined")
        self.assertEqual(
            question,
            "Code:\nx = 1\nprint(y)\n\nTraceback:\nNameError: name 'y' is not defined")

    def test_code_is_kept_unchanged(self):
        code = 'names = ["Ana", "Ben"]\nprint(names[2])'
        question = make_question(code, "IndexError: list index out of range")
        self.assertIn(code, question)


if __name__ == "__main__":
    unittest.main()
