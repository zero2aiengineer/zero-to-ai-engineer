"""Episode 2: train the Part 9 router (logistic regression on cached all-MiniLM-L6-v2 embeddings),
predict every message out-of-fold (5 folds grouped by template), for both made-up groups.
'before' trains on group A wording only; 'varied' also trains on group B rewrites (notes only)."""
import sys, json, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedGroupKFold
from data02 import A, B, y, groups, embed
EA, EB = embed()
def oof(train_on_b):
    pa, pb = np.zeros((len(A), 6)), np.zeros((len(A), 6))
    for tr, te in StratifiedGroupKFold(5, shuffle=True, random_state=9).split(EA, y, groups):
        X, Y = EA[tr], y[tr]
        if train_on_b: X, Y = np.vstack([X, EB[tr]]), np.concatenate([Y, y[tr]])
        m = LogisticRegression(max_iter=1000, random_state=9).fit(X, Y)
        pa[te], pb[te] = m.predict_proba(EA[te]), m.predict_proba(EB[te])
    return pa, pb
out = {"y": y.tolist(), "text_a": [r["text"] for r in A], "text_b": [r["text"] for r in B]}
for name, flag in [("before", False), ("varied", True)]:
    pa, pb = oof(flag)
    out[name] = {"a": pa.round(4).tolist(), "b": pb.round(4).tolist()}
json.dump(out, open("preds02.json", "w"))
print("messages per group", len(A), "returns per group", int((y == 1).sum()), "templates", len(set(groups)))
