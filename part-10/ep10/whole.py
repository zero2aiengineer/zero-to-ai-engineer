"""The whole pipeline in one file: draw pairs, train the toy CLIP, label and search held-out drawings."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import torch; torch.manual_seed(10)
from draw import make
from toyclip import *
from lab import zero_shot, search, COL
pairs = make(240, 30, seed=10)
X = to_tensor([im for im, c, a in pairs])
M = minilm([c for im, c, a in pairs])
model = ToyCLIP()
opt = torch.optim.Adam(model.parameters(), lr=1e-3)
for epoch in range(60):
    for i in torch.randperm(300).split(32):
        loss = clip_loss(model, X[i], M[i])
        opt.zero_grad(); loss.backward(); opt.step()
model.eval()
print(zero_shot(model, COL, "colour"))
print(search(model, "a red book with a torn corner"))
