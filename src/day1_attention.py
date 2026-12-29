import torch

words = ["name", "total", "defined"]

# Made-up embeddings: 2 numbers per word
x = torch.tensor([[1.0, 0.0],
                  [0.9, 0.5],
                  [0.0, 1.0]])

# 1. Compare every word with every word
scores = x @ x.T / (2 ** 0.5)

# 2. Turn each row of scores into shares that add up to 1
weights = torch.softmax(scores, dim=1)

# 3. Each word becomes a weighted mix of all the words
output = weights @ x

for word, row in zip(words, weights):
    shares = ", ".join(f"{w}={s:.2f}" for w, s in zip(words, row.tolist()))
    print(f"{word} attends to: {shares}")

print("New vectors:\n", output)