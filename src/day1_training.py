import torch
from torch import nn

torch.manual_seed(42)  # same starting point on every run
device = "cuda" if torch.cuda.is_available() else "cpu"

# Training data: inputs and correct answers (y = 2x + 1)
x = torch.tensor([[1.0], [2.0], [3.0], [4.0]], device=device)
y = torch.tensor([[3.0], [5.0], [7.0], [9.0]], device=device)

model = nn.Linear(1, 1).to(device)   # computes: weight * x + bias
loss_fn = nn.MSELoss()               # average squared error
optimizer = torch.optim.SGD(model.parameters(), lr=0.05)

for step in range(1, 501):
    prediction = model(x)            # 1. guess
    loss = loss_fn(prediction, y)    # 2. measure the error
    optimizer.zero_grad()            # 3. clear old gradients
    loss.backward()                  # 4. calculate new gradients
    optimizer.step()                 # 5. adjust weight and bias

    if step % 100 == 0:
        print(f"step {step}: loss = {loss.item():.6f}")

print("weight:", model.weight.item())
print("bias:", model.bias.item())

test = torch.tensor([[10.0]], device=device)
print("prediction for x=10:", model(test).item())