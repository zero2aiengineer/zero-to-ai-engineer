"""Train the toy CLIP on 300 drawn pairs; save weights and the loss per epoch. Timings: local, one machine."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, time, torch, numpy as np
from draw import make
from toyclip import ToyCLIP, clip_loss, to_tensor, minilm
torch.manual_seed(10); torch.use_deterministic_algorithms(True); torch.set_num_threads(1)
PX = int(sys.argv[1]) if len(sys.argv) > 1 else 7  # title size in pixels
TAG = "" if PX == 7 else f"_title{PX}"
train = make(240, 30, seed=10, title_px=PX)
X = to_tensor([im for im, _, _ in train])
M = minilm([cap for _, cap, _ in train])
model = ToyCLIP()
opt = torch.optim.Adam(model.parameters(), lr=1e-3)
g = torch.Generator().manual_seed(10)
EPOCHS, B = 60, 32
hist = []
t0 = time.time()
for ep in range(EPOCHS):
    order = torch.randperm(len(X), generator=g)
    tot, n = 0.0, 0
    for s in range(0, len(X) - B + 1, B):
        idx = order[s:s + B]
        loss = clip_loss(model, X[idx], M[idx])
        opt.zero_grad(); loss.backward(); opt.step()
        tot += loss.item(); n += 1
    hist.append(round(tot / n, 3))
    if ep % 10 == 0 or ep == EPOCHS - 1:
        print(ep, hist[-1], round(time.time() - t0, 1), flush=True)
secs = round(time.time() - t0, 1)
torch.save(model.state_dict(), f"toyclip{TAG}.pt")
json.dump({"loss": hist, "seconds": secs, "epochs": EPOCHS, "batch": B, "pairs": len(X)}, open(f"train_log{TAG}.json", "w"))
print("seconds", secs, "params", sum(p.numel() for p in model.parameters()))
