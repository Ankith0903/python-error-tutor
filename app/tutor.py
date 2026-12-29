"""Load the base model with the LoRA adapter and explain one Python error.

Run from the project folder:  python app\\tutor.py
"""
from pathlib import Path

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL = "Qwen/Qwen2.5-1.5B-Instruct"
ROOT = Path(__file__).resolve().parent.parent
ADAPTER = ROOT / "models" / "adapter_v3b"


def load_tutor():
    tokenizer = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float16, use_kernels=False).to("cuda")
    model = PeftModel.from_pretrained(model, ADAPTER)
    model.eval()
    return tokenizer, model


def make_question(code, traceback):
    # Same layout as the training data: the code, then the traceback
    return f"Code:\n{code}\n\nTraceback:\n{traceback}"


def explain(tokenizer, model, code, traceback):
    prompt = make_question(code, traceback)
    inputs = tokenizer.apply_chat_template(
        [{"role": "user", "content": prompt}], add_generation_prompt=True,
        return_tensors="pt", return_dict=True).to("cuda")
    output = model.generate(**inputs, max_new_tokens=300, do_sample=False)
    return tokenizer.decode(output[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True)


if __name__ == "__main__":
    code = 'names = ["Ana", "Ben"]\nprint(names[2])'
    traceback = (
        "Traceback (most recent call last):\n"
        '  File "app.py", line 2, in <module>\n'
        "    print(names[2])\n"
        "          ~~~~~^^^\n"
        "IndexError: list index out of range"
    )
    tokenizer, model = load_tutor()
    print(explain(tokenizer, model, code, traceback))
