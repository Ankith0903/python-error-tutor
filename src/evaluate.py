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

mode = sys.argv[1] if len(sys.argv) > 1 else "plain"
if mode not in ("plain", "prompted", "finetuned"):
    sys.exit("Usage: python src\\evaluate.py plain|prompted|finetuned")

tokenizer = AutoTokenizer.from_pretrained(MODEL)
model = AutoModelForCausalLM.from_pretrained(
    MODEL, dtype=torch.float16, use_kernels=False).to("cuda")
if mode == "finetuned":
        model = PeftModel.from_pretrained(model, ROOT / "models" / "adapter_15B")
model.eval()

split = sys.argv[2] if len(sys.argv) > 2 else "test"
if split not in ("test", "final_test"):
    sys.exit("The second word must be test or final_test")
test_lines = (ROOT / "data" / f"{split}.jsonl").read_text(encoding="utf-8").splitlines()
results = []
for line in test_lines:
    case = json.loads(line)
    prompt = case["question"]
    if mode == "prompted":
        prompt = INSTRUCTION + prompt

    inputs = tokenizer.apply_chat_template(
        [{"role": "user", "content": prompt}], add_generation_prompt=True,
        return_tensors="pt", return_dict=True).to("cuda")
    output = model.generate(**inputs, max_new_tokens=300, do_sample=False)
    new_tokens = output[0][inputs["input_ids"].shape[1]:]
    answer = tokenizer.decode(new_tokens, skip_special_tokens=True)

    results.append({
        "error": case["error"],
        "answer": answer,
        "fix_runs": fix_runs(extract_fix(answer)),
        "format_ok": all(p in answer for p in ["Error:", "Cause:", "Fix:", "Tip:"]),
        "words": len(answer.split()),
    })

label = mode if mode == "finetuned" else f"original_{mode}"
(ROOT / "results").mkdir(exist_ok=True)
path = ROOT / "results" / f"{label}_{split}.jsonl"
path.write_text("".join(json.dumps(r) + "\n" for r in results), encoding="utf-8")

total = len(results)
print(f"Mode: {mode}")
print(f"Fix runs: {sum(r['fix_runs'] for r in results)}/{total}")
print(f"Format followed: {sum(r['format_ok'] for r in results)}/{total}")
print(f"Average words: {sum(r['words'] for r in results) / total:.0f}")