from data import *   # cases, replies, labels, ids
from sklearn.metrics import *
def flag(case, reply):
    ok = case["must_include"] in reply
    return "ok" if ok else "bad"
truth = [labels[i] for i in ids]
flags = [flag(cases[replies[i]["case"]],
              replies[i]["reply"]) for i in ids]
print(confusion_matrix(truth, flags,
                       labels=["ok", "bad"]))
p = precision_score(truth, flags, pos_label="bad")
r = recall_score(truth, flags, pos_label="bad")
print(f"precision {p:.3f}  recall {r:.3f}")
