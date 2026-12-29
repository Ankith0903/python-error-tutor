"""Usage: python src\\eval_v3.py MODE SPLIT
MODE: plain, prompted, or an attempt name such as v3.   SPLIT: dev or final2."""
import json
import sys
from pathlib import Path

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

from scoring import extract_fix, fix_runs

MODEL = "Qwen/Qwen2.5-1.5B-Instruct"
ROOT = Path(__file__).resolve().parent.parent
INSTRUCTION = ("Reply with exactly four parts: Error:, Cause:, "
               "Fix: (corrected code in a ```python block), Tip:.\n\n")

if len(sys.argv) != 3 or sys.argv[2] not in ("dev", "final2"):
    sys.exit(__doc__)
mode, split = sys.argv[1], sys.argv[2]
use_adapter = mode not in ("plain", "prompted")
adapter = ROOT / "models" / f"adapter_{mode}"
if use_adapter and not adapter.exists():
    sys.exit(f"No adapter folder: {adapter}")


def load(name):
    text = (ROOT / "data" / f"{name}.jsonl").read_text(encoding="utf-8")
    return [json.loads(line) for line in text.splitlines()]


# dev = the two sets we have already looked at, minus the flawed 'jsons' case
cases = load("final2") if split == "final2" else [
    c for c in load("test") + load("final_test") if "import jsons" not in c["broken"]]

tokenizer = AutoTokenizer.from_pretrained(MODEL)
model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float16, use_kernels=False).to("cuda")
if use_adapter:
    model = PeftModel.from_pretrained(model, adapter)
model.eval()

results = []
for case in cases:
    prompt = (INSTRUCTION if mode == "prompted" else "") + case["question"]
    inputs = tokenizer.apply_chat_template(
        [{"role": "user", "content": prompt}], add_generation_prompt=True,
        return_tensors="pt", return_dict=True).to("cuda")
    output = model.generate(**inputs, max_new_tokens=300, do_sample=False)
    answer = tokenizer.decode(output[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True)
    results.append({"broken": case["broken"], "answer": answer,
                    "fix_runs": fix_runs(extract_fix(answer)),
                    "format_ok": all(p in answer for p in ["Error:", "Cause:", "Fix:", "Tip:"]),
                    "words": len(answer.split())})

(ROOT / "results").mkdir(exist_ok=True)
path = ROOT / "results" / f"{mode}_{split}.jsonl"
path.write_text("".join(json.dumps(r) + "\n" for r in results), encoding="utf-8")

# A readable copy for hand-grading
report = "".join(f"===== {i}. runs: {r['fix_runs']}\n{r['broken']}\n----- answer\n{r['answer']}\n"
                 for i, r in enumerate(results, 1))
path.with_suffix(".txt").write_text(report, encoding="utf-8")

total = len(results)
print(f"Mode: {mode}  Split: {split}")
print(f"Fix runs: {sum(r['fix_runs'] for r in results)}/{total}")
print(f"Format followed: {sum(r['format_ok'] for r in results)}/{total}")
print(f"Average words: {sum(r['words'] for r in results) / total:.0f}")
