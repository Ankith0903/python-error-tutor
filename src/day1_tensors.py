import torch

# Use the GPU if available, otherwise the CPU
device = "cuda" if torch.cuda.is_available() else "cpu"

# A 2x2 tensor (2 rows, 2 columns) placed on the device
a = torch.tensor([[1.0, 2.0],
                  [3.0, 4.0]], device=device)

print("Shape:", a.shape)
print("Device:", a.device)
print("Times 2:\n", a * 2)
print("Matrix multiply:\n", a @ a)