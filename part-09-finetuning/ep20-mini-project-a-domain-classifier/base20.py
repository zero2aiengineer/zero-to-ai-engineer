"""Step 3: baselines on the same test (47) and hard (42) sets, with bootstrap 95% intervals (10,000 resamples, seed 9)."""
import os, sys, json, pathlib
os.environ["HF_HUB_OFFLINE"] = "1"
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import numpy as np
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from data import texts, y, tr, LABELS
HERE = pathlib.Path(__file__).parent
P = json.load(open(HERE / "probs.json"))
RULES = [("returns", ["return", "refund", "send back", "damaged"]),          # episode 10's rules,
         ("orders", ["bk-", "order", "shipped", "dispatched", "tracking"]),   # written from the templates
         ("delivery", ["deliver", "ship to", "couriers", "postage"]),
         ("account", ["log in", "password", "account", "email", "address", "unsubscribe"]),
         ("stock", ["stock", "paperback", "preorder", "copies", "available", "back"])]
def keywords(t):
    t = t.lower()
    return next((LABELS.index(l) for l, ws in RULES if any(w in t for w in ws)), LABELS.index("other"))
from sentence_transformers import SentenceTransformer
enc = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", device="cpu")
TX = [texts[i] for i in tr]; TY = [y[i] for i in tr]
lr = LogisticRegression(max_iter=1000, random_state=9).fit(enc.encode(TX), TY)
maj = DummyClassifier(strategy="most_frequent").fit(np.zeros((len(TY), 1)), TY)
def boot(right, seed=9, n=10_000):
    r = np.array(right, float); rng = np.random.default_rng(seed)
    m = r[rng.integers(0, len(r), (n, len(r)))].mean(1)
    return np.percentile(m, [2.5, 97.5])
out, acc, ci = {}, {}, {}
for s in ["test", "hard"]:
    X, Y = P[s + "_text"], P[s + "_y"]
    preds = {"majority": maj.predict(np.zeros((len(X), 1))).tolist(), "keyword rules": [keywords(x) for x in X],
             "logistic reg.": lr.predict(enc.encode(X)).tolist(), "LoRA router": [int(np.argmax(p)) for p in P[s]]}
    for k, p in preds.items():
        out[f"{s}/{k}"] = [int(a == b) for a, b in zip(p, Y)]
        acc[s, k] = np.mean(out[f"{s}/{k}"]); ci[s, k] = boot(out[f"{s}/{k}"])
print("router         test 47  hard 42  hard 95% interval")
for k in ["majority", "keyword rules", "logistic reg.", "LoRA router"]:
    print(f"{k:<14} {acc['test', k]:.3f}    {acc['hard', k]:.3f}    {ci['hard', k][0]:.3f} to {ci['hard', k][1]:.3f}")
for k, short in [("keyword rules", "rules"), ("logistic reg.", "logreg")]:
    for s in ["test", "hard"]:
        d = np.array(out[f"{s}/LoRA router"]) - np.array(out[f"{s}/{k}"]); lo, hi = boot(d)
        print(f"LoRA - {short:<7}{s} {d.mean():+.3f}  paired {lo:+.3f} to {hi:+.3f}")
json.dump(out, open(HERE / "base.json", "w"))
