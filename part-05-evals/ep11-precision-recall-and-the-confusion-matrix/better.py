from data import *
from sklearn.metrics import *
ALSO = {"3-5 working days": "three to five",
        "30 days": "thirty days"}
def flag2(case, reply):
    m = case["must_include"]
    alt = ALSO.get(m, m)
    ok = m in reply or alt in reply
    return "ok" if ok else "bad"
truth = [labels[i] for i in ids]
flags = [flag2(cases[replies[i]["case"]],
               replies[i]["reply"]) for i in ids]
print(confusion_matrix(truth, flags,
                       labels=["ok", "bad"]))
p = precision_score(truth, flags, pos_label="bad")
r = recall_score(truth, flags, pos_label="bad")
print(f"precision {p:.3f}  recall {r:.3f}")
