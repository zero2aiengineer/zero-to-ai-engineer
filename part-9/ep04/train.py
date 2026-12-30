"""Train one way on one task, in its own process, and print the real numbers.
usage: python train.py METHOD TASK [FOLD]   METHOD = full | head | adapter, TASK = route | lookup"""
import json, os, resource, sys, time, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import torch, torch.nn as nn
from safetensors.torch import save_file
from transformers import AutoModel, AutoTokenizer
from common import BASE, ROUTES, LOOKUPS, Router, add_adapters, load_split, lookup_of

METHOD, TASK = sys.argv[1], sys.argv[2]
FOLD = int(sys.argv[3]) if len(sys.argv) > 3 else 0
EPOCHS, BATCH, M = 10, 16, 16
LR = {"full": 5e-5, "head": 1e-2, "adapter": 1e-3}[METHOD]
torch.manual_seed(9); torch.set_num_threads(8)

train, test = load_split(fold=FOLD)
names = ROUTES if TASK == "route" else LOOKUPS
label = (lambda r: names.index(r["label"])) if TASK == "route" else (lambda r: names.index(lookup_of(r["text"])))
tok = AutoTokenizer.from_pretrained(BASE)
enc = lambda rows: tok([r["text"] for r in rows], padding=True, truncation=True, max_length=64, return_tensors="pt")

encoder = AutoModel.from_pretrained(BASE)
if METHOD == "adapter": add_adapters(encoder, M)
model = Router(encoder, len(names))
for n, p in model.named_parameters():
    if METHOD == "full": p.requires_grad = True
    elif METHOD == "head": p.requires_grad = n.startswith("head.")
    else: p.requires_grad = n.startswith("head.") or ".down." in n or ".up." in n or ("encoder.layer" in n and "LayerNorm" in n)
trainable = {n: p for n, p in model.named_parameters() if p.requires_grad}
total = sum(p.numel() for p in model.parameters())
n_train = sum(p.numel() for p in trainable.values())

opt = torch.optim.AdamW(trainable.values(), lr=LR)
lossf = nn.CrossEntropyLoss()
X, Y = train, torch.tensor([label(r) for r in train])
t0 = time.perf_counter()
for ep in range(EPOCHS):
    model.train()
    g = torch.Generator().manual_seed(9 + ep); order = torch.randperm(len(X), generator=g)
    tot = 0.0
    for i in range(0, len(X), BATCH):
        idx = order[i:i + BATCH]
        out = model(enc([X[j] for j in idx]))
        loss = lossf(out, Y[idx]); opt.zero_grad(); loss.backward(); opt.step()
        tot += loss.item() * len(idx)
    last_loss = tot / len(X)
secs = time.perf_counter() - t0

model.eval()
with torch.no_grad():
    pred = model(enc(test)).argmax(-1)
acc = (pred == torch.tensor([label(r) for r in test])).float().mean().item()
grad_bytes = sum(p.grad.numel() * p.grad.element_size() for p in trainable.values() if p.grad is not None)
opt_bytes = sum(v.numel() * v.element_size() for s in opt.state.values() for v in s.values() if torch.is_tensor(v))

out_dir = pathlib.Path(os.environ.get("OUT", "ckpt")); out_dir.mkdir(exist_ok=True)
path = out_dir / f"{METHOD}_{TASK}.safetensors"
save_file({n: p.detach().contiguous() for n, p in trainable.items()}, str(path))
print(json.dumps({"method": METHOD, "task": TASK, "fold": FOLD, "total_params": total, "trainable": n_train,
  "pct": round(100 * n_train / total, 3), "file_bytes": path.stat().st_size, "train_s": round(secs, 1),
  "final_loss": round(last_loss, 3), "test_acc": round(acc, 3), "n_test": len(test), "grad_MB": round(grad_bytes / 1e6, 2),
  "adam_MB": round(opt_bytes / 1e6, 2), "peak_rss_MB": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6)}))
