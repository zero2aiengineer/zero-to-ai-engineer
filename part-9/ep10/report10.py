"""Confusion matrix, per-class report, bootstrap intervals and the regression check, from preds.json."""
import json, sys, pathlib
import numpy as np
from sklearn.metrics import confusion_matrix, classification_report, accuracy_score
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from data import texts, LABELS
P = json.load(open(pathlib.Path(__file__).parent / "preds.json"))
H = [json.loads(l)["text"] for l in open(pathlib.Path(__file__).resolve().parents[1] / "shared/hard_test_ep10.jsonl")]
y_te, y_hard = np.array(P["y_te"]), np.array(P["y_hard"])
print("test counts", np.bincount(y_te, minlength=6).tolist())
for k in ["majority", "rules", "logreg", "lora"]:
    print(k, "test", round(accuracy_score(y_te, P[k]["te"]), 3), "hard", round(accuracy_score(y_hard, P[k]["hard"]), 3))

def boot(y, p, n=10_000, seed=9):
    rng = np.random.default_rng(seed); right = (np.asarray(p) == y).astype(float)
    idx = rng.integers(0, len(right), size=(n, len(right)))
    return np.percentile(right[idx].mean(1), [2.5, 97.5]).round(3)

print("== bootstrap 95% intervals")
for k in ["rules", "logreg", "lora"]:
    print(k, "test", boot(y_te, P[k]["te"]), "hard", boot(y_hard, P[k]["hard"]))

print("== lora, test (47)")
print(confusion_matrix(y_te, P["lora"]["te"], labels=range(6)))
print(classification_report(y_te, P["lora"]["te"], labels=range(6), target_names=LABELS, digits=2, zero_division=0))
print("== lora, hard (42)")
print(confusion_matrix(y_hard, P["lora"]["hard"], labels=range(6)))
print(classification_report(y_hard, P["lora"]["hard"], labels=range(6), target_names=LABELS, digits=2, zero_division=0))
print("== rules, hard (42)")
print(classification_report(y_hard, P["rules"]["hard"], labels=range(6), target_names=LABELS, digits=2, zero_division=0))

print("== regression check: old = logreg (ep 1), new = lora (ep 5)")
for name, ys, xs, key in [("test", y_te, [texts[i] for i in P["te"]], "te"), ("hard", y_hard, H, "hard")]:
    old, new = np.array(P["logreg"][key]), np.array(P["lora"][key])
    fixed = [(xs[i], LABELS[ys[i]], LABELS[old[i]]) for i in range(len(ys)) if old[i] != ys[i] and new[i] == ys[i]]
    broke = [(xs[i], LABELS[ys[i]], LABELS[new[i]]) for i in range(len(ys)) if old[i] == ys[i] and new[i] != ys[i]]
    print(name, "fixed", len(fixed), "broke", len(broke), "both wrong", int(((old != ys) & (new != ys)).sum()))
    for b in broke: print("  BROKE", b)
    for f in fixed: print("  fixed", f)
print("== lora misses on hard")
for i, (t, p) in enumerate(zip(y_hard, P["lora"]["hard"])):
    if t != p: print(" ", H[i], "|", LABELS[t], "->", LABELS[p])
print("== rules misses on hard", sum(np.array(P["rules"]["hard"]) != y_hard))
