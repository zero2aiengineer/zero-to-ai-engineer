"""QLoRA idea by hand: frozen 4-bit (NF4-style) MiniLM linears + trainable LoRA, router task (CPU)."""
import os, sys, json, re, time, pathlib, torch, torch.nn as nn, torch.nn.functional as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ["HF_HUB_OFFLINE"] = "1"
from transformers import AutoModel, AutoTokenizer
from sklearn.model_selection import GroupShuffleSplit
from q4 import nf4_style_levels, quantise, dequantise, size
MINI = "sentence-transformers/all-MiniLM-L6-v2"
LV = nf4_style_levels()

class Q4LoRA(nn.Module):
    """Frozen 4-bit base weight + trainable low-rank update B @ A."""
    def __init__(self, lin, r=8, alpha=16, quant=True):
        super().__init__()
        w = lin.weight.detach()
        self.shape, self.quant = w.shape, quant
        if quant:
            p, s = quantise(w, LV)
            self.register_buffer("packed", p); self.register_buffer("scale", s)
        else:
            self.register_buffer("w", w.clone())
        self.register_buffer("bias", lin.bias.detach().clone())
        self.A = nn.Parameter(torch.randn(r, w.shape[1]) * 0.01)
        self.B = nn.Parameter(torch.zeros(w.shape[0], r))
        self.k = alpha / r
    def base(self):
        return dequantise(self.packed, self.scale, LV).reshape(self.shape) if self.quant else self.w
    def forward(self, x):
        W = self.base()  # dequantise 4-bit
        lora = x @ self.A.T @ self.B.T * self.k
        return F.linear(x, W, self.bias) + lora

def wrap(model, quant):
    for p in model.parameters():
        p.requires_grad_(False)
    for layer in model.encoder.layer:
        for parent in (layer.attention.self, layer.attention.output, layer.intermediate, layer.output):
            for nm, mod in list(parent.named_children()):
                if isinstance(mod, nn.Linear):
                    setattr(parent, nm, Q4LoRA(mod, quant=quant))
    return model

# data: same dedupe + template split as episode 1
SHARED = pathlib.Path(__file__).resolve().parents[1] / "shared"
rows = [json.loads(l) for l in (SHARED / "messages.jsonl").open()]
def norm(t):
    t = re.sub(r"[^a-z0-9 -]", "", t.lower()); return re.sub(r"^hi |thanks$", "", t).strip()
def template(t):
    t = re.sub(r"bk-\d+", "<o>", norm(t))
    for b in ["the quiet garden", "maps of the sea", "python for beginners", "a year of soups",
              "the lighthouse keeper", "stars over lisbon", "small habits", "the clockmaker"]:
        t = t.replace(b, "<b>")
    for c in ["france", "spain", "ireland", "germany", "canada", "japan"]:
        t = t.replace(c, "<c>")
    return t
seen, uniq = set(), []
for r in rows:
    if norm(r["text"]) not in seen:
        seen.add(norm(r["text"])); uniq.append(r)
texts = [r["text"] for r in uniq]
LABELS = sorted({r["label"] for r in uniq})
y = torch.tensor([LABELS.index(r["label"]) for r in uniq])
tr, te = next(GroupShuffleSplit(1, test_size=0.25, random_state=9).split(texts, y, [template(t) for t in texts]))
tok = AutoTokenizer.from_pretrained(MINI)
enc = tok(texts, padding=True, truncation=True, max_length=32, return_tensors="pt")

def embed(model, idx):
    m = enc["attention_mask"][idx].unsqueeze(-1).float()
    h = model(input_ids=enc["input_ids"][idx], attention_mask=enc["attention_mask"][idx]).last_hidden_state
    return (h * m).sum(1) / m.sum(1)

def run(quant):
    torch.manual_seed(9)
    model = wrap(AutoModel.from_pretrained(MINI), quant)
    head = nn.Linear(384, len(LABELS))
    train = [p for p in model.parameters() if p.requires_grad] + list(head.parameters())
    opt = torch.optim.AdamW(train, lr=2e-3)
    t0 = time.perf_counter()
    for epoch in range(8):
        perm = torch.tensor(tr)[torch.randperm(len(tr))]
        for i in range(0, len(perm), 16):
            b = perm[i:i + 16]
            loss = F.cross_entropy(head(embed(model, b)), y[b])
            opt.zero_grad(); loss.backward(); opt.step()
    secs = time.perf_counter() - t0
    with torch.no_grad():
        pred = head(embed(model, torch.tensor(te))).argmax(1)
    acc = (pred == y[te]).float().mean().item()
    lin = [m for m in model.modules() if isinstance(m, Q4LoRA)]
    base_lin = sum((size(m.packed, m.scale) if quant else m.w.numel() * 4) for m in lin)
    n_train = sum(p.numel() for p in train)
    moments = sum(s[k].numel() * 4 for s in opt.state.values() for k in ("exp_avg", "exp_avg_sq"))
    LAST.update(secs=round(secs, 1), loss=round(loss.item(), 3), adam_mb=round(moments / 1e6, 2), acc=round(acc, 3))
    if VERBOSE: print("quant" if quant else "fp32 ", "linears", len(lin), "base linear MB", round(base_lin / 1e6, 2),
          "trainable", n_train, "trainable MB", round(n_train * 4 / 1e6, 2), "adam MB", round(moments / 1e6, 2),
          "loss", round(loss.item(), 3), "acc", round(acc, 3), int((pred == y[te]).sum()), "/", len(te), "secs", round(secs, 1))
    return round(base_lin / 1e6, 2), n_train, f"{int((pred == y[te]).sum())}/{len(te)}"

LAST, VERBOSE = {}, __name__ == "__main__"
if __name__ == "__main__":
  print("train", len(tr), "test", len(te))
  ref = AutoModel.from_pretrained(MINI)
  with torch.no_grad():
      a = embed(ref, torch.arange(len(texts)))
      q = embed(wrap(AutoModel.from_pretrained(MINI), True), torch.arange(len(texts)))  # B=0: base only
  print("mean cosine fp32 vs 4-bit base, 180 texts", round(F.cosine_similarity(a, q).mean().item(), 4))
  run(False)
  run(True)
