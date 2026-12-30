"""Episode 2: the short outputs shown on screen (same predictions as metrics02.py, scored with Fairlearn)."""
import sys, json
import numpy as np
from sklearn.metrics import accuracy_score
from fairlearn.metrics import (MetricFrame, selection_rate, false_negative_rate,
    true_positive_rate, false_positive_rate,
    demographic_parity_difference, equalized_odds_difference)
P = json.load(open("preds02.json"))
y = np.array(P["y"] * 2)                              # true labels, A then B
pred = np.argmax(np.vstack([P["before"]["a"], P["before"]["b"]]), 1)
grp = np.array(["A"] * 180 + ["B"] * 180)             # made-up group
yt, yp = (y == 1).astype(int), (pred == 1).astype(int)   # 1 = refund queue
step = sys.argv[1]
if step == "hook":
    mf = MetricFrame(metrics=accuracy_score, y_true=y, y_pred=pred, sensitive_features=grp)
    print(f"overall accuracy {mf.overall:.3f}")
    for g, v in mf.by_group.items(): print(f"group {g} accuracy {v:.3f}")
if step == "split":
    mf = MetricFrame(metrics={"acc": accuracy_score}, y_true=y, y_pred=pred, sensitive_features=grp)
    fn = MetricFrame(metrics={"fnr": false_negative_rate}, y_true=yt, y_pred=yp, sensitive_features=grp)
    for g in "AB":
        print(f"{g}  accuracy {mf.by_group['acc'][g]:.3f}  refund FNR {fn.by_group['fnr'][g]:.3f}")
if step == "parity":
    mf = MetricFrame(metrics=selection_rate, y_true=yt, y_pred=yp, sensitive_features=grp)
    for g, v in mf.by_group.items(): print(f"{g}  selection rate {v:.3f}")
    print(f"demographic parity diff {demographic_parity_difference(yt, yp, sensitive_features=grp):.3f}")
if step == "odds":
    mf = MetricFrame(metrics={"tpr": true_positive_rate, "fpr": false_positive_rate},
                     y_true=yt, y_pred=yp, sensitive_features=grp)
    for g in "AB": print(f"{g}  TPR {mf.by_group['tpr'][g]:.3f}  FPR {mf.by_group['fpr'][g]:.3f}")
    d = mf.difference()                               # max minus min, per metric
    print(f"TPR gap {d['tpr']:.3f}  FPR gap {d['fpr']:.3f}")
    print(f"equalised odds diff {equalized_odds_difference(yt, yp, sensitive_features=grp):.3f}")
