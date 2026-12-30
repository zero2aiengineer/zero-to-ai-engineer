"""Four routers for episode 10: majority class, keyword rules, logistic regression on frozen
MiniLM embeddings (the previous model, episode 1) and LoRA r=8 (episode 5). Local only."""
import os, json, pathlib, sys
os.environ["HF_HUB_OFFLINE"] = "1"
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import numpy as np, torch
from data import texts, y, LABELS
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression

HERE = pathlib.Path(__file__).parent
hard = [json.loads(l) for l in (pathlib.Path(__file__).resolve().parents[1] / "shared/hard_test_ep10.jsonl").open()]
hard_texts = [h["text"] for h in hard]
hard_y = [LABELS.index(h["label"]) for h in hard]

RULES = [("returns", ["return", "refund", "send back", "damaged"]),
         ("orders", ["bk-", "order", "shipped", "dispatched", "tracking"]),
         ("delivery", ["deliver", "ship to", "couriers", "postage"]),
         ("account", ["log in", "password", "account", "email", "address", "unsubscribe"]),
         ("stock", ["stock", "paperback", "preorder", "copies", "available", "back"])]

def keywords(text):
    t = text.lower()
    for label, words in RULES:
        if any(w in t for w in words):
            return LABELS.index(label)
    return LABELS.index("other")

_enc = None
def embed(xs):
    global _enc
    if _enc is None:
        from sentence_transformers import SentenceTransformer
        _enc = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", device="cpu")
    return _enc.encode(list(xs), batch_size=64)

def fit_majority(tr):
    m = DummyClassifier(strategy="most_frequent").fit(np.zeros((len(tr), 1)), [y[i] for i in tr])
    return lambda xs: m.predict(np.zeros((len(xs), 1))).tolist()

def fit_rules(tr):
    return lambda xs: [keywords(x) for x in xs]

def fit_logreg(tr, X=None):
    X = embed(texts) if X is None else X
    m = LogisticRegression(max_iter=1000, random_state=9).fit(X[tr], [y[i] for i in tr])
    return lambda xs: m.predict(embed(xs)).tolist()

def fit_lora(tr, seed=9):
    from transformers import AutoModelForSequenceClassification, AutoTokenizer
    from peft import LoraConfig, get_peft_model
    name = "sentence-transformers/all-MiniLM-L6-v2"
    tok = AutoTokenizer.from_pretrained(name)
    torch.manual_seed(seed)
    base = AutoModelForSequenceClassification.from_pretrained(name, num_labels=6)
    model = get_peft_model(base, LoraConfig(r=8, lora_alpha=8, lora_dropout=0.1,
                           target_modules=["query", "value"], task_type="SEQ_CLS"))
    opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=2e-3)
    g = torch.Generator().manual_seed(seed)
    torch.manual_seed(seed)          # as episode 5's train()
    for ep in range(20):
        model.train()
        order = torch.randperm(len(tr), generator=g).tolist()
        for s in range(0, len(order), 16):
            idx = [tr[j] for j in order[s:s + 16]]
            b = tok([texts[i] for i in idx], padding=True, return_tensors="pt")
            out = model(**b, labels=torch.tensor([y[i] for i in idx]))
            opt.zero_grad(); out.loss.backward(); opt.step()
    model.eval()
    @torch.no_grad()
    def predict(xs):
        return model(**tok(list(xs), padding=True, return_tensors="pt")).logits.argmax(1).tolist()
    return predict
