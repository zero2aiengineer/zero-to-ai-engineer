"""Shared bits for ep04: data (deduped, template-grouped split), model with mean pooling, Houlsby-style adapter."""
import json, os, re, sys, pathlib
import torch, torch.nn as nn
from sklearn.model_selection import StratifiedGroupKFold
SHARED = pathlib.Path(os.environ.get("SHARED", str(pathlib.Path(__file__).resolve().parents[1] / "shared")))
sys.path.insert(0, str(SHARED))
from make_messages import LABELS, BOOKS, COUNTRIES  # read-only use of the shared generator's template lists
BASE = "sentence-transformers/all-MiniLM-L6-v2"
ROUTES = list(LABELS)                      # orders returns delivery stock account other
LOOKUPS = ["order", "book", "none"]        # task B: what to look up first

def norm(s):
    s = s.strip().lower()
    s = re.sub(r"^hi, ", "", s); s = re.sub(r" thanks$", "", s)
    return s.rstrip("?.!")

def template_of(text):
    """Return the index of the template that produced this text (the 'group')."""
    t = norm(text)
    alt = lambda xs: "(" + "|".join(re.escape(x.lower()) for x in xs) + ")"
    k = 0
    for lab in ROUTES:
        for tpl in LABELS[lab]:
            pat = re.escape(norm(tpl)).replace(r"\{o\}", r"bk-\d{4}").replace(r"\{b\}", alt(BOOKS)).replace(r"\{c\}", alt(COUNTRIES))
            if re.fullmatch(pat, t): return k
            k += 1
    raise ValueError(text)

def lookup_of(text):
    if re.search(r"BK-\d{4}", text, re.I): return "order"
    if any(b.lower() in text.lower() for b in BOOKS): return "book"
    return "none"

def load_split(verbose=False, fold=0):
    rows = [json.loads(l) for l in open(SHARED / "messages.jsonl")]
    seen, uniq = set(), []
    for r in rows:                         # dedupe on normalised text
        key = norm(r["text"])
        if key not in seen: seen.add(key); uniq.append(r)
    groups = [template_of(r["text"]) for r in uniq]
    y = [ROUTES.index(r["label"]) for r in uniq]
    sgkf = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=9)
    tr, te = list(sgkf.split(uniq, y, groups))[fold]
    train = [uniq[i] for i in tr]; test = [uniq[i] for i in te]
    if verbose:
        print("messages", len(rows), "unique", len(uniq), "templates", len(set(groups)))
        print("train", len(train), "test", len(test), "shared templates", len(set(groups[i] for i in tr) & set(groups[i] for i in te)))
    return train, test

class Adapter(nn.Module):
    """Houlsby-style bottleneck: d -> m, nonlinearity, m -> d, plus an internal skip connection."""
    def __init__(self, d, m):
        super().__init__()
        self.down, self.up, self.act = nn.Linear(d, m), nn.Linear(m, d), nn.GELU()
        for lin in (self.down, self.up):   # near-zero init, so the module starts close to the identity
            nn.init.normal_(lin.weight, std=1e-3); nn.init.zeros_(lin.bias)
    def forward(self, x):
        return x + self.up(self.act(self.down(x)))

def add_adapters(encoder, m):
    """Two adapters per layer: after the attention output projection and after the feed-forward
    projection, before the skip connection and layer norm (BertSelfOutput / BertOutput)."""
    for layer in encoder.encoder.layer:
        d = layer.attention.output.dense.out_features
        layer.attention.output.dense = nn.Sequential(layer.attention.output.dense, Adapter(d, m))
        layer.output.dense = nn.Sequential(layer.output.dense, Adapter(d, m))

class Router(nn.Module):
    def __init__(self, encoder, n_labels):
        super().__init__()
        self.encoder = encoder
        self.head = nn.Linear(encoder.config.hidden_size, n_labels)
    def forward(self, batch):
        h = self.encoder(**batch).last_hidden_state
        mask = batch["attention_mask"].unsqueeze(-1).float()
        return self.head((h * mask).sum(1) / mask.sum(1))   # mean pooling, then a linear head
