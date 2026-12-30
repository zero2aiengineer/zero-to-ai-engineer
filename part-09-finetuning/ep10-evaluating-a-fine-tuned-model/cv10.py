"""Repeated grouped cross-validation: 5 folds x 5 repeats, no template in both train and test."""
import sys, pathlib, time, json
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import numpy as np, torch
torch.set_num_threads(4)
from sklearn.model_selection import StratifiedGroupKFold
from models10 import *
from data import groups
X = embed(texts); yy = np.array(y)
res = {k: [] for k in ["majority", "rules", "logreg", "lora"]}
t0 = time.perf_counter()
for rep in range(5):
    cv = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=rep)
    for tr, te in cv.split(texts, y, groups):
        tr, te = list(tr), list(te)
        assert not {groups[i] for i in tr} & {groups[i] for i in te}
        xs = [texts[i] for i in te]
        for k, f in [("majority", fit_majority(tr)), ("rules", fit_rules(tr)),
                     ("logreg", fit_logreg(tr, X)), ("lora", fit_lora(tr))]:
            res[k].append(float(np.mean(np.array(f(xs)) == yy[te])))
    print("repeat", rep, {k: round(float(np.mean(v[-5:])), 3) for k, v in res.items()}, flush=True)
for k, v in res.items():
    v = np.array(v)
    print(f"{k:9s} mean {v.mean():.3f} sd {v.std(ddof=1):.3f} folds {v.min():.3f}-{v.max():.3f} n={len(v)}")
print("minutes", round((time.perf_counter() - t0) / 60, 1))
json.dump(res, open("cv.json", "w"))
