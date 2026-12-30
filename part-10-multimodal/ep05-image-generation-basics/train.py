"""Train the toy on CPU (about 22 minutes here, local, one machine). Saves toy.pt and loss.json."""
import json, sys, time
import numpy as np
import torch
import torch.nn.functional as F
sys.path.insert(0, ".")
from shapes import dataset
from toy import Net, noisy, T, NULL

torch.manual_seed(0); torch.set_num_threads(8)
X, y = dataset(1000, seed=0)
x0 = torch.tensor(X, dtype=torch.float32)[:, None] / 127.5 - 1    # scale to [-1, 1]
lab = torch.tensor(y)
net = Net()
print("parameters:", sum(p.numel() for p in net.parameters()))
opt = torch.optim.Adam(net.parameters(), lr=1e-3)
STEPS, B, P_UNCOND = int(sys.argv[1]) if len(sys.argv) > 1 else 4000, 128, 0.1
log, t0 = [], time.time()
for step in range(1, STEPS + 1):
    i = torch.randint(0, len(x0), (B,))
    x, c = x0[i], lab[i].clone()
    c[torch.rand(B) < P_UNCOND] = NULL                    # drop the label 10% of the time
    t = torch.randint(1, T + 1, (B,))
    eps = torch.randn_like(x)
    loss = F.mse_loss(net(noisy(x, t, eps), t, c), eps)  # || eps - eps_theta ||^2
    opt.zero_grad(); loss.backward(); opt.step()
    log.append(loss.item())
    if step % 500 == 0:
        print(step, round(float(np.mean(log[-500:])), 4), round(time.time() - t0, 1), "s")
torch.save(net.state_dict(), "toy.pt")
json.dump({"loss": log, "seconds": round(time.time() - t0, 1), "steps": STEPS, "batch": B}, open("loss.json", "w"))
