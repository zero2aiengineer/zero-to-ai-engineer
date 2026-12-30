import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent))
from common import *
c = r = 0
for row in TRAIN + TEST:
    c += score(row["chosen"]); r += score(row["rejected"])
    if score(row["chosen"]) <= score(row["rejected"]): print("CHECK", row["prompt"], score(row["chosen"]), score(row["rejected"]))
print("chosen mean", round(c / 52, 2), "rejected mean", round(r / 52, 2))
print(sum(score(x["chosen"]) == 4 for x in TRAIN+TEST), sum(score(x["rejected"]) == 4 for x in TRAIN+TEST))
for x in TRAIN+TEST:
    ch = check(x["chosen"])
    if not all(ch.values()): print("chosen fails", x["prompt"], ch)
