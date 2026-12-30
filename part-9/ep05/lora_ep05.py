"""LoRA on the Bookshop Helper router, all local (HF_HUB_OFFLINE=1, cached MiniLM only)."""
import os, time
os.environ["HF_HUB_OFFLINE"] = "1"
import torch
from transformers import AutoTokenizer
from data import texts, y, tr, te, LABELS

NAME = "sentence-transformers/all-MiniLM-L6-v2"
tok = AutoTokenizer.from_pretrained(NAME)
torch.set_num_threads(4)

def batch(idx):
    return tok([texts[i] for i in idx], padding=True, return_tensors="pt")

@torch.no_grad()
def logits(model, idx=te):
    model.eval()
    return model(**batch(idx)).logits

def acc(model, idx=te):
    p = logits(model, idx).argmax(1)
    return round((p == torch.tensor([y[i] for i in idx])).float().mean().item(), 3)

def train(model, epochs=20, lr=2e-3, bs=16, seed=9):
    g = torch.Generator().manual_seed(seed)
    torch.manual_seed(seed)
    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=lr)
    t0, losses = time.perf_counter(), []
    for ep in range(epochs):
        model.train(); total = 0.0
        order = torch.randperm(len(tr), generator=g).tolist()
        for s in range(0, len(order), bs):
            idx = [tr[j] for j in order[s:s + bs]]
            out = model(**batch(idx), labels=torch.tensor([y[i] for i in idx]))
            opt.zero_grad(); out.loss.backward(); opt.step()
            total += out.loss.item() * len(idx)
        losses.append(round(total / len(tr), 3))
    return losses, round(time.perf_counter() - t0, 1)

def misses(model, idx=te):
    p = logits(model, idx).argmax(1).tolist()
    return [(texts[i], LABELS[k]) for i, k in zip(idx, p) if k != y[i]]
