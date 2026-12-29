from transformers import AutoTokenizer

# Downloads only the tokenizer (a few MB), not the model
tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-0.5B-Instruct")

text = "NameError: name 'total' is not defined"
ids = tokenizer.encode(text)          # text -> numbers

print("Tokens:", tokenizer.convert_ids_to_tokens(ids))
print("IDs:", ids)
print("Count:", len(ids))
print("Decoded:", tokenizer.decode(ids))  # numbers -> text