"""Usage: python src\\train_v3.py ATTEMPT_NAME [EPOCHS] [LEARNING_RATE]   e.g. python src\\train_v3.py v3 3"""
import sys
from pathlib import Path

import torch
from datasets import load_dataset
from peft import LoraConfig
from transformers import AutoModelForCausalLM, AutoTokenizer
from trl import SFTConfig, SFTTrainer

MODEL = "Qwen/Qwen2.5-1.5B-Instruct"
ROOT = Path(__file__).resolve().parent.parent

if len(sys.argv) < 2 or sys.argv[1] in ("plain", "prompted"):
    sys.exit(__doc__)
name = sys.argv[1]
epochs = float(sys.argv[2]) if len(sys.argv) > 2 else 3
lr = float(sys.argv[3]) if len(sys.argv) > 3 else 1e-4
adapter_dir = ROOT / "models" / f"adapter_{name}"
assert torch.cuda.is_available(), "GPU not found"

tokenizer = AutoTokenizer.from_pretrained(MODEL)
model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.bfloat16, use_kernels=False)
dataset = load_dataset("json", data_files=str(ROOT / "data" / "train_v3.jsonl"), split="train")

lora = LoraConfig(r=16, lora_alpha=32, lora_dropout=0.05, task_type="CAUSAL_LM",
                  target_modules=["q_proj", "k_proj", "v_proj", "o_proj"])
config = SFTConfig(
    output_dir=str(ROOT / "models" / "checkpoints"), num_train_epochs=epochs,
    per_device_train_batch_size=4, learning_rate=lr, max_length=512, bf16=True,
    logging_steps=10, save_strategy="no", report_to="none", seed=42)

trainer = SFTTrainer(model=model, args=config, train_dataset=dataset,
                     processing_class=tokenizer, peft_config=lora)
trainer.train()
trainer.save_model(str(adapter_dir))
print("Adapter saved to", adapter_dir)
print("Peak GPU memory (GB):", round(torch.cuda.max_memory_allocated() / 1e9, 2))
