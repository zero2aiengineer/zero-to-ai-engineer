import json
from collections import Counter
lab = json.load(open("labels_200.json"))
human, judge = lab["human"], lab["judge"]
c = Counter(zip(human, judge))
tpr = c["P", "P"] / human.count("P")
tnr = c["F", "F"] / human.count("F")
v = json.load(open("batch.json"))["verdicts"]
obs = v.count("P") / len(v)
fixed = (obs + tnr - 1) / (tpr + tnr - 1)
print(f"TPR {tpr:.2f}  TNR {tnr:.2f}")
print(f"observed {obs:.2f}  corrected {fixed:.3f}")
