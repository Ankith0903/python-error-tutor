"""Checks on the training and final test files.

Run from the project folder:  python -m unittest discover tests -v
"""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TRAIN = ROOT / "data" / "train_v3.jsonl"
FINAL = ROOT / "data" / "final2.jsonl"
TRACE_MARK = "\n\nTraceback:\n"


def read_lines(path):
    text = path.read_text(encoding="utf-8")
    return [json.loads(line) for line in text.splitlines() if line.strip()]


class TrainingFileTests(unittest.TestCase):
    def setUp(self):
        self.examples = read_lines(TRAIN)

    def test_has_examples(self):
        self.assertGreater(len(self.examples), 200)

    def test_each_example_is_user_then_assistant(self):
        for i, ex in enumerate(self.examples):
            roles = [m["role"] for m in ex["messages"]]
            self.assertEqual(roles, ["user", "assistant"], f"example {i}")

    def test_questions_have_code_and_traceback(self):
        for i, ex in enumerate(self.examples):
            question = ex["messages"][0]["content"]
            self.assertTrue(question.startswith("Code:\n"), f"example {i}")
            self.assertIn(TRACE_MARK, question, f"example {i}")

    def test_answers_have_all_four_parts(self):
        for i, ex in enumerate(self.examples):
            answer = ex["messages"][1]["content"]
            self.assertTrue(answer.startswith("Error: "), f"example {i}")
            for part in ["Cause:", "Fix:", "```python", "Tip:"]:
                self.assertIn(part, answer, f"example {i}")

    def test_no_duplicate_questions(self):
        questions = [ex["messages"][0]["content"] for ex in self.examples]
        self.assertEqual(len(questions), len(set(questions)))


class FinalFileTests(unittest.TestCase):
    def setUp(self):
        self.cases = read_lines(FINAL)

    def test_twenty_cases(self):
        self.assertEqual(len(self.cases), 20)

    def test_question_matches_broken_code(self):
        for i, case in enumerate(self.cases):
            code = case["question"][len("Code:\n"):].split(TRACE_MARK)[0]
            self.assertEqual(code, case["broken"], f"case {i}")

    def test_no_final_case_appears_in_training(self):
        train_text = " ".join(ex["messages"][0]["content"] for ex in read_lines(TRAIN))
        for i, case in enumerate(self.cases):
            self.assertNotIn(case["broken"], train_text, f"case {i} appears in training data")


if __name__ == "__main__":
    unittest.main()
