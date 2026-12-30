import json
from collections import Counter
v = json.load(open("verdicts_ep14.json"))
def winner(old_first, new_first):
    a = {"A": "old", "B": "new"}[old_first]
    b = {"A": "new", "B": "old"}[new_first]
    return a if a == b else "tie"
res = [winner(x, y) for x, y in
       zip(v["old_first"], v["new_first"])]
print(Counter(res))
won, lost = res.count("new"), res.count("old")
print("new win rate:", won / (won + lost))
