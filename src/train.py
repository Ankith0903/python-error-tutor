from pathlib import Path

import torch
from datasets import load_dataset
from peft import LoraConfig
from transformers import AutoModelForCausalLM, AutoTokenizer
from trl import SFTConfig, SFTTrainer

MODEL = "Qwen/Qwen2.5-1.5B-Instruct"
ROOT = Path(__file__).resolve().parent.parent
ADAPTER_DIR = ROOT / "models" / "adapter_15B"

assert torch.cuda.is_available(), "GPU not found"

tokenizer = AutoTokenizer.from_pretrained(MODEL)
model = AutoModelForCausalLM.from_pretrained(
    MODEL, dtype=torch.bfloat16, use_kernels=False
)

dataset = load_dataset("json", data_files=str(ROOT / "data" / "train.jsonl"), split="train")
dataset = dataset.select_columns(["messages"])

lora = LoraConfig(
    r=16,               # size of the adapter
    lora_alpha=32,      # strength of the adapter
    lora_dropout=0.05,  # helps reduce memorising
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],  # attention layers
    task_type="CAUSAL_LM",
)

config = SFTConfig(
    output_dir=str(ROOT / "models" / "checkpoints"),
    num_train_epochs=3,             # passes through the data
    per_device_train_batch_size=4,  # examples per step
    learning_rate=2e-4,
    max_length=512,
    bf16=True,                      # memory-saving number format
    logging_steps=10,
    save_strategy="no",
    report_to="none",
    seed=42,
)

trainer = SFTTrainer(
    model=model, args=config, train_dataset=dataset,
    processing_class=tokenizer, peft_config=lora,
)
trainer.model.print_trainable_parameters()
trainer.train()
trainer.save_model(str(ADAPTER_DIR))

print("Adapter saved to", ADAPTER_DIR)
print("Peak GPU memory (GB):", round(torch.cuda.max_memory_allocated() / 1e9, 2))