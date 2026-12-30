import json
from collections import Counter
def load(f): return json.load(open(f))
outs = load("outputs_50.json")["outputs"]
notes = load("notes_50.json")    # one per failure
groups = load("groups_50.json")  # names you chose
print(len(notes), "of", len(outs), "fail")
count = Counter(groups.values())
for g, n in count.most_common(3):
    print(n, g)
