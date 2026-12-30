"""Bookshop Helper message router: all-MiniLM-L6-v2 (cached) + a small new head.
Made-up data, local CPU run, seeded."""
import copy, io, os, sys
os.environ["HF_HUB_OFFLINE"] = "1"          # use the local cache only
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import torch
from torch import nn
from torch.optim import AdamW
from transformers import AutoModel, AutoTokenizer
from data import load

torch.manual_seed(9)
NAME = "sentence-transformers/all-MiniLM-L6-v2"
LABELS = ["orders", "returns", "delivery", "stock", "account", "other"]

class Router(nn.Module):
    def __init__(self):
        super().__init__()
        self.encoder = AutoModel.from_pretrained(NAME)   # pretrained weights
        self.head = nn.Linear(384, len(LABELS))          # new, random weights
    def forward(self, batch):
        out = self.encoder(**batch).last_hidden_state
        mask = batch["attention_mask"].unsqueeze(-1)
        vec = (out * mask).sum(1) / mask.sum(1)          # mean of token vectors
        return self.head(vec)

tok = AutoTokenizer.from_pretrained(NAME)
model = Router()
cfg = model.encoder.config
_, _, train, test = load()
loss_fn = nn.CrossEntropyLoss()
_g = torch.Generator().manual_seed(9)

def enc(rows):
    x = tok([r["text"] for r in rows], padding=True, return_tensors="pt")
    return x, torch.tensor([LABELS.index(r["label"]) for r in rows])

def batches(rows, size):
    model.train()
    order = torch.randperm(len(rows), generator=_g).tolist()
    for i in range(0, len(rows), size):
        yield enc([rows[j] for j in order[i:i + size]])

def route(texts):
    model.eval()
    with torch.no_grad():
        x = tok(texts, padding=True, return_tensors="pt")
        return [LABELS[i] for i in model(x).argmax(1)]

def accuracy(rows):
    said = route([r["text"] for r in rows])
    return round(sum(s == r["label"] for s, r in zip(said, rows)) / len(rows), 3)

def wrong(rows):
    said = route([r["text"] for r in rows])
    return [(r["text"], r["label"], s) for s, r in zip(said, rows) if s != r["label"]]

count = lambda m: sum(p.numel() for p in m.parameters())
show = lambda t: [round(v, 4) for v in t.tolist()]
tiny = lambda t: [float(f"{v:.2g}") for v in t.tolist()]

def size_mb(m):
    buf = io.BytesIO(); torch.save(m.state_dict(), buf)
    return round(buf.tell() / 1e6, 1)

def snapshot(m):
    return copy.deepcopy(m.state_dict())

def _block(k):
    if ".embeddings." in k: return "embeddings"
    if ".layer." in k: return "layer " + k.split(".layer.")[1].split(".")[0]
    return None

def change(before, m):
    """Relative change per block: size of (after - before) / size of before, in %."""
    d, b = {}, {}
    for k, v in m.state_dict().items():
        blk = _block(k) if k.startswith("encoder") and v.is_floating_point() else None
        if blk is None: continue
        d[blk] = d.get(blk, 0) + (v - before[k]).pow(2).sum().item()
        b[blk] = b.get(blk, 0) + before[k].pow(2).sum().item()
    return {k: round(100 * (d[k] / b[k]) ** 0.5, 2) for k in d}

def moved(before, m):
    enc_ = [(k, v) for k, v in m.state_dict().items() if k.startswith("encoder") and v.is_floating_point()]
    n = sum((v != before[k]).sum().item() for k, v in enc_)
    return f"{n:,} of {sum(v.numel() for _, v in enc_):,}"
