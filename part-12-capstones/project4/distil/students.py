"""Episode 11: train the two small routers (students) on the large model's labels (teacher).
Reused from Part 9 by reference: frozen MiniLM embeddings + a logistic-regression head (#1, #10),
LoRA r 8 on a cached model (#5), out-of-fold predictions grouped by template (#20).
Cached models only (HF_HUB_OFFLINE=1), CPU, fixed seeds. Timings are local, one machine."""
import json, os, time
os.environ.setdefault("HF_HUB_OFFLINE", "1")
import torch
from sklearn.model_selection import StratifiedGroupKFold
from transformers import AutoModel, AutoModelForSequenceClassification, AutoTokenizer, logging
from peft import LoraConfig, get_peft_model
from .data import PROJECT, LABELS, SETS, template
from .candidates import PLAN

logging.set_verbosity_error(); logging.disable_progress_bar()
torch.set_num_threads(4)
SEED = 9

def training_set(by="teacher"):
    """Texts, label ids and templates from results/teacher_labels.jsonl (written by episode 10).
    by='teacher': the large model's labels (what we really have); by='shop': the shop's own labels,
    on the same texts, only to measure what the teacher's mistakes cost. Invalid teacher replies are dropped."""
    rows = [json.loads(l) for l in (PROJECT / "results" / "teacher_labels.jsonl").open()]
    kept = [r for r in rows if r["teacher"] in LABELS]
    X = [r["text"] for r in kept]
    return X, [LABELS.index(r[by]) for r in kept], [template(t) for t in X]

# ---- A: all-MiniLM-L6-v2 (frozen) + 6-label logistic-regression head --------------------------------
A_NAME = PLAN["A"]["base"]
_enc, _cache = {}, {}

def embed(texts):
    """Mean-pooled, length-normalised MiniLM vectors (the model card's recipe), 384 numbers each. Frozen."""
    if not _enc:
        _enc["tok"] = AutoTokenizer.from_pretrained(A_NAME)
        _enc["model"] = AutoModel.from_pretrained(A_NAME).eval()
    new = [t for t in dict.fromkeys(texts) if t not in _cache]
    if new:
        with torch.no_grad():
            b = _enc["tok"](new, padding=True, truncation=True, max_length=128, return_tensors="pt")
            h = _enc["model"](**b).last_hidden_state
            m = b["attention_mask"].unsqueeze(-1).float()
            v = torch.nn.functional.normalize((h * m).sum(1) / m.sum(1), dim=-1)
        _cache.update(zip(new, v))
    return torch.stack([_cache[t] for t in texts])

def train_a(X, Y, seed=SEED, steps=300):
    """Logistic regression trained step by step (full batch, AdamW) so the loss can be watched."""
    torch.manual_seed(seed)
    E, y = embed(X), torch.tensor(Y)
    head = torch.nn.Linear(E.shape[1], len(LABELS))
    opt = torch.optim.AdamW(head.parameters(), lr=0.1, weight_decay=1e-3)
    t0 = time.perf_counter(); losses = []
    for _ in range(steps):
        loss = torch.nn.functional.cross_entropy(head(E), y)
        opt.zero_grad(); loss.backward(); opt.step(); losses.append(loss.item())
    return head.eval(), losses, time.perf_counter() - t0

@torch.no_grad()
def probs_a(head, xs):
    return torch.softmax(head(embed(list(xs))), -1).tolist()

# ---- B: SmolLM2-135M-Instruct + LoRA r 8 + 6-label head ------------------------------------------------
B_NAME, B_LORA = PLAN["B"]["base"], PLAN["B"]["lora"]
_btok = {}

def btok():
    if not _btok:
        _btok["t"] = AutoTokenizer.from_pretrained(B_NAME)
    return _btok["t"]

def new_b():
    m = AutoModelForSequenceClassification.from_pretrained(B_NAME, num_labels=len(LABELS), dtype=torch.float32)
    m.config.pad_token_id = btok().pad_token_id
    return get_peft_model(m, LoraConfig(r=B_LORA["r"], lora_alpha=B_LORA["alpha"], lora_dropout=B_LORA["dropout"],
                                        target_modules=B_LORA["target_modules"], task_type="SEQ_CLS"))

def train_b(X, Y, seed=SEED, epochs=20, batch=16, lr=2e-3):
    """Part 9 #5's recipe: AdamW 2e-3, batch 16, 20 epochs, seed 9. Mean loss per epoch."""
    torch.manual_seed(seed)
    model = new_b()
    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=lr)
    g = torch.Generator().manual_seed(seed); torch.manual_seed(seed)
    t0 = time.perf_counter(); losses = []
    for _ in range(epochs):
        model.train(); el = []
        order = torch.randperm(len(X), generator=g).tolist()
        for s in range(0, len(order), batch):
            idx = order[s:s + batch]
            b = btok()([X[i] for i in idx], padding=True, return_tensors="pt")
            out = model(**b, labels=torch.tensor([Y[i] for i in idx]))
            opt.zero_grad(); out.loss.backward(); opt.step(); el.append(out.loss.item())
        losses.append(sum(el) / len(el))
    return model.eval(), losses, time.perf_counter() - t0

@torch.no_grad()
def probs_b(model, xs):
    xs = list(xs); out = []
    for s in range(0, len(xs), 32):
        b = btok()(xs[s:s + 32], padding=True, return_tensors="pt")
        out += torch.softmax(model(**b).logits, -1).tolist()
    return out

TRAIN = {"A": (train_a, probs_a), "B": (train_b, probs_b)}

# ---- out-of-fold predictions and scores ----------------------------------------------------------------
def oof(kind, X, Y, G):
    """5 folds grouped by template (no template in both halves): every training message is predicted
    by a model that never saw it or its template. Used to choose the model and the threshold."""
    fit, prob = TRAIN[kind]
    P = [None] * len(X)
    for a, b in StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=SEED).split(X, Y, G):
        assert not {G[i] for i in a} & {G[i] for i in b}
        m = fit([X[i] for i in a], [Y[i] for i in a])[0]
        for i, p in zip(b, prob(m, [X[i] for i in b])):
            P[i] = p
    return P

def top(p): return max(range(len(p)), key=p.__getitem__)

def score(P, Y): return sum(top(p) == y for p, y in zip(P, Y))

def held_out(kind, model):
    """Probabilities on test (47) and hard (42), scored against the shop's labels."""
    prob = TRAIN[kind][1]
    return {s: {"p": prob(model, [r["text"] for r in SETS[s]]), "y": [LABELS.index(r["label"]) for r in SETS[s]]}
            for s in ("test", "hard")}

def trainable(m):
    if isinstance(m, torch.nn.Linear): return sum(p.numel() for p in m.parameters())
    return sum(p.numel() for p in m.parameters() if p.requires_grad)

# ---- choose the model and the threshold, on out-of-fold predictions only -------------------------------
def choose(oofs, Y, tie=0.02):
    """Higher out-of-fold agreement with the teacher wins; within 0.02 (about 3 of 132), the smaller model (A)."""
    a, b = score(oofs["A"], Y) / len(Y), score(oofs["B"], Y) / len(Y)
    return "B" if b > a + tie else "A"

def thresholds(P, Y, grid=None):
    """For each threshold: how many go to the large model, and how often the rest agree with the teacher."""
    rows = []
    for th in grid or [round(0.5 + i / 100, 2) for i in range(50)]:
        keep = [max(p) >= th for p in P]
        ans = [top(p) == y for p, y, k in zip(P, Y, keep) if k]
        rows.append({"th": th, "fallback": keep.count(False), "share": round(keep.count(False) / len(P), 3),
                     "agree": round(sum(ans) / len(ans), 3) if ans else None})
    return rows

def pick_threshold(P, Y, target=0.95, cap=0.20):
    """plan/fallback.yaml: the lowest threshold whose answered agreement is at least 0.95, within the
    fallback cap (plan/metrics.yaml, 0.20). If none meets both, the cap wins: the highest threshold
    still within the cap, and the shortfall is reported, not hidden."""
    rows = thresholds(P, Y)
    ok = [r for r in rows if r["share"] <= cap and r["agree"] >= target]
    if ok: return ok[0], True
    return [r for r in rows if r["share"] <= cap][-1], False
