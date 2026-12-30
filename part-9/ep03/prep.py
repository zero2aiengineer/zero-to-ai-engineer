"""Fine-tuning #3: prepare the router's training set (made-up Bookshop Helper messages)."""
import collections, json, os, random, re, statistics
os.environ.setdefault("HF_HUB_OFFLINE", "1")   # cached models only, nothing downloaded
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import StratifiedKFold, StratifiedGroupKFold

LABELS = ["orders", "returns", "delivery", "stock", "account", "other"]
_model = None

def load(path="messages.jsonl"):
    return [json.loads(line) for line in open(path)]

def counts(rows):
    c = collections.Counter(r["label"] for r in rows)
    return {k: c[k] for k in LABELS}

def lengths(rows):
    n = [len(r["text"].split()) for r in rows]
    return {"min": min(n), "median": statistics.median(n), "max": max(n)}

def norm(text):
    """lower case, drop punctuation, squeeze spaces"""
    text = re.sub(r"[^\w\s-]", "", text.lower())
    return " ".join(text.split())

def dedupe(rows, key=norm):
    seen, out = set(), []
    for r in rows:
        if key(r["text"]) not in seen:
            seen.add(key(r["text"])); out.append(r)
    return out

def embed(texts):
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        _model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    return _model.encode(list(texts), normalize_embeddings=True)

def cosine(a, b):
    ea, eb = embed([a, b])
    return round(float(ea @ eb), 3)

def near_pairs(rows, thr=0.9):
    e = embed(r["text"] for r in rows)
    s = np.triu(e @ e.T, 1)
    return [(int(i), int(j)) for i, j in zip(*np.where(s >= thr))]

def groups(rows, thr=0.9):
    """near-duplicates (cosine >= thr) share one group id"""
    parent = list(range(len(rows)))
    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]; i = parent[i]
        return i
    for i, j in near_pairs(rows, thr):
        parent[find(i)] = find(j)
    return [find(i) for i in range(len(rows))]

def cross_label(rows, pairs):
    """near-duplicate pairs whose two labels differ"""
    return sum(rows[i]["label"] != rows[j]["label"] for i, j in pairs)

def folds(rows, split="random"):
    y = [r["label"] for r in rows]
    if split == "random":
        return list(StratifiedKFold(5, shuffle=True, random_state=9).split(rows, y))
    return list(StratifiedGroupKFold(5, shuffle=True, random_state=9).split(rows, y, groups(rows)))

def straddle(rows, split="random"):
    """near-duplicate pairs with one text in train and one in test (first fold)"""
    a, b = folds(rows, split)[0]
    test = set(b.tolist())
    return sum((i in test) != (j in test) for i, j in near_pairs(rows))

def flip(labels, frac, seed, to=None):
    """give frac of the labels a wrong label: random, or always `to`"""
    rng, out = random.Random(seed), list(labels)
    pool = [i for i in range(len(out)) if out[i] != to]
    for i in rng.sample(pool, round(frac * len(out))):
        out[i] = to or rng.choice([l for l in LABELS if l != out[i]])
    return out

def score(rows, split="random", weights=None, noise=0.0, to=None, test_noise=0.0, seeds=1):
    """5-fold cross-validation of logistic regression on MiniLM embeddings"""
    X, y = embed(r["text"] for r in rows), np.array([r["label"] for r in rows])
    acc, f1 = [], []
    for a, b in folds(rows, split):
        for s in range(seeds):
            yt = flip(y[a], noise, s, to) if noise else y[a]
            yb = np.array(flip(y[b], test_noise, s)) if test_noise else y[b]
            clf = LogisticRegression(max_iter=1000, class_weight=weights).fit(X[a], yt)
            p = clf.predict(X[b])
            acc.append(accuracy_score(yb, p)); f1.append(f1_score(yb, p, average="macro"))
    return {"accuracy": round(float(np.mean(acc)), 3), "macro_f1": round(float(np.mean(f1)), 3)}

def leaks(rows, key=norm):
    """test rows whose (normalised) text is also in train, random 80/20 split"""
    from sklearn.model_selection import train_test_split
    tr, te = train_test_split(rows, test_size=0.2, random_state=9, stratify=[r["label"] for r in rows])
    seen = {key(r["text"]) for r in tr}
    return sum(key(r["text"]) in seen for r in te), len(te)

def group_split(rows):
    """first fold of StratifiedGroupKFold: about 80% train, 20% test"""
    a, b = folds(rows, "group")[0]
    return [rows[i] for i in a], [rows[i] for i in b]

def to_chat(r):
    return {"messages": [
        {"role": "user", "content": r["text"]},
        {"role": "assistant", "content": r["label"]}]}
