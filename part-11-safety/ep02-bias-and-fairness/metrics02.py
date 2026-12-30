"""Episode 2: per-group metrics, own code checked against Fairlearn. Positive = routed to 'returns'."""
import json, sys
import numpy as np
from fairlearn.metrics import (MetricFrame, selection_rate, false_negative_rate,
                               demographic_parity_difference, equalized_odds_difference)
from sklearn.metrics import accuracy_score
P = json.load(open("preds02.json")); R = 1   # index of 'returns'
def report(name):
    y = np.array(P["y"] * 2); grp = np.array(["A"] * 180 + ["B"] * 180)
    pred = np.argmax(np.vstack([P[name]["a"], P[name]["b"]]), 1)
    yt, yp = (y == R).astype(int), (pred == R).astype(int)
    # own code
    own = {}
    for g in "AB":
        m = grp == g
        tp = ((yp == 1) & (yt == 1) & m).sum(); fn = ((yp == 0) & (yt == 1) & m).sum()
        fp = ((yp == 1) & (yt == 0) & m).sum(); tn = ((yp == 0) & (yt == 0) & m).sum()
        own[g] = dict(acc=(pred[m] == y[m]).mean(), sel=yp[m].mean(), fnr=fn / (tp + fn),
                      tpr=tp / (tp + fn), fpr=fp / (fp + tn), fn=int(fn), pos=int(tp + fn))
    dpd = abs(own["A"]["sel"] - own["B"]["sel"])
    eod = max(abs(own["A"]["tpr"] - own["B"]["tpr"]), abs(own["A"]["fpr"] - own["B"]["fpr"]))
    # Fairlearn
    mf = MetricFrame(metrics={"accuracy": accuracy_score}, y_true=y, y_pred=pred, sensitive_features=grp)
    mfb = MetricFrame(metrics={"selection": selection_rate, "fnr": false_negative_rate},
                      y_true=yt, y_pred=yp, sensitive_features=grp)
    f_dpd = demographic_parity_difference(yt, yp, sensitive_features=grp)
    f_eod = equalized_odds_difference(yt, yp, sensitive_features=grp)
    print(f"== {name}")
    print(f"overall accuracy {mf.overall['accuracy']:.3f}")
    for g in "AB":
        o = own[g]
        print(f"group {g}: accuracy {o['acc']:.3f}  selection {o['sel']:.3f}  FNR {o['fnr']:.3f} ({o['fn']}/{o['pos']})  FPR {o['fpr']:.3f}")
    print(f"demographic parity diff {dpd:.3f}   equalised odds diff {eod:.3f}")
    print(f"fairlearn: acc A {mf.by_group['accuracy']['A']:.3f} B {mf.by_group['accuracy']['B']:.3f}  "
          f"FNR A {mfb.by_group['fnr']['A']:.3f} B {mfb.by_group['fnr']['B']:.3f}  dpd {f_dpd:.3f}  eod {f_eod:.3f}")
    assert np.isclose(dpd, f_dpd) and np.isclose(eod, f_eod)
    assert np.isclose(own["B"]["fnr"], mfb.by_group["fnr"]["B"]) and np.isclose(own["A"]["acc"], mf.by_group["accuracy"]["A"])
    print("own code matches fairlearn: True")
    return pred
pb = report("before"); pv = report("varied")
y = np.array(P["y"])
print("-- group B refund messages missed before:")
for i in np.where((y == R) & (pb[180:] != R))[0][:6]:
    print(f"  {P['text_b'][i]!r} -> {['orders','returns','delivery','stock','account','other'][pb[180+i]]}")
