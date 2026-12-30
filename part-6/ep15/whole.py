import json
from helpcentre import pages, search
from measure import faithfulness, relevance

D = json.load(open("replies_ep15.json"))
q = D["question"]
top = [p for p, _ in search(q)]
ctx = "\n\n".join(pages[p] for p in top)
for k, a in D["replies"].items():
    f = faithfulness(a, ctx)
    ar = relevance(q, a)
    print(k, f, ar)
