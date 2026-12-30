"""Print the on-screen outputs for episode 10 from preds.json and cv.json (no training here)."""
import json, sys, pathlib
import numpy as np
from sklearn.metrics import confusion_matrix, classification_report
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
from data import texts, LABELS
P = json.load(open(HERE / "preds.json")); CV = json.load(open(HERE / "cv.json"))
H = [json.loads(l)["text"] for l in open(pathlib.Path(__file__).resolve().parents[1] / "shared/hard_test_ep10.jsonl")]
Y = {"te": np.array(P["y_te"]), "hard": np.array(P["y_hard"])}
M = ["majority", "rules", "logreg", "lora"]

def acc(k, s): return float(np.mean(np.array(P[k][s]) == Y[s]))
def boot(right, n=10_000, seed=9):
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(right), size=(n, len(right)))
    return np.percentile(right[idx].mean(1), [2.5, 97.5])
def ci(k, s): return boot((np.array(P[k][s]) == Y[s]).astype(float))

cmd = sys.argv[1]
if cmd == "test":
    print("model     test accuracy (47 messages)")
    for k in M: print(f"{k:9s} {acc(k, 'te'):.3f}")
if cmd == "counts":
    print("test messages per class:")
    print(" ".join(f"{l} {c}" for l, c in zip(LABELS, np.bincount(Y['te'], minlength=6))))
if cmd == "matrix":
    cm = confusion_matrix(Y["te"], P["lora"]["te"], labels=range(6))
    print("true \\ predicted  ord ret del sto acc oth")
    for l, row in zip(LABELS, cm): print(f"{l:16s}" + "".join(f"{v:4d}" for v in row))
if cmd == "report":
    print(classification_report(Y[sys.argv[3]], P[sys.argv[2]][sys.argv[3]], labels=range(6), target_names=LABELS, zero_division=0))
if cmd == "boot":
    for k in ["rules", "logreg", "lora"]:
        lo, hi = ci(k, "te"); print(f"{k:7s} {acc(k, 'te'):.3f}  95% interval {lo:.3f} to {hi:.3f}")
if cmd == "cv":
    for k in M:
        v = np.array(CV[k]); print(f"{k:9s} mean {v.mean():.3f}  folds {v.min():.3f} to {v.max():.3f}")
    lo, ru = np.array(CV["lora"]), np.array(CV["rules"])
    print(f"lora vs rules: better {int((lo > ru).sum())}, tied {int((lo == ru).sum())}, worse {int((lo < ru).sum())} of 25")
if cmd == "hard":
    print("model     test (47)  hard (42)  hard 95% interval")
    for k in M:
        lo, hi = ci(k, "hard"); print(f"{k:9s} {acc(k, 'te'):.3f}      {acc(k, 'hard'):.3f}      {lo:.3f} to {hi:.3f}")
if cmd == "misses":
    for i, (t, p) in enumerate(zip(Y["hard"], P["lora"]["hard"])):
        if t != p: print(f"{H[i]} | {LABELS[t]} -> {LABELS[p]}")
if cmd == "regress":
    for s, xs in [("te", [texts[i] for i in P["te"]]), ("hard", H)]:
        y, old, new = Y[s], np.array(P["logreg"][s]), np.array(P["lora"][s])
        fixed = int(((old != y) & (new == y)).sum()); broke = int(((old == y) & (new != y)).sum())
        d = (new == y).astype(float) - (old == y).astype(float)
        lo, hi = boot(d)
        print(f"{'test' if s == 'te' else 'hard'}: fixed {fixed}, broke {broke}, change {d.mean():+.3f}")
        print(f"  95% interval {lo:+.3f} to {hi:+.3f}")
if cmd == "broke":
    for s, xs in [("te", [texts[i] for i in P["te"]]), ("hard", H)]:
        y, old, new = Y[s], np.array(P["logreg"][s]), np.array(P["lora"][s])
        for i in np.where((old == y) & (new != y))[0]: print(f"{s}: {xs[i]} -> {LABELS[new[i]]}")
