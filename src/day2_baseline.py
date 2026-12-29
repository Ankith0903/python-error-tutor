import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL = "Qwen/Qwen2.5-0.5B-Instruct"
device = "cuda" if torch.cuda.is_available() else "cpu"

tokenizer = AutoTokenizer.from_pretrained(MODEL)
model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float16).to(device)

error = """Traceback (most recent call last):
  File "app.py", line 3, in <module>
    print("Total: " + total)
TypeError: can only concatenate str (not "int") to str"""

messages = [{"role": "user", "content": "Explain this Python error and fix it:\n" + error}]

# Format the chat the way this model expects, then tokenize
inputs = tokenizer.apply_chat_template(
    messages, add_generation_prompt=True, return_tensors="pt", return_dict=True
).to(device)

output = model.generate(**inputs, max_new_tokens=200, do_sample=False)

# Show only the new tokens, not the question
new_tokens = output[0][inputs["input_ids"].shape[1]:]
print(tokenizer.decode(new_tokens, skip_special_tokens=True))
print("Peak GPU memory (GB):", round(torch.cuda.max_memory_allocated() / 1e9, 2))