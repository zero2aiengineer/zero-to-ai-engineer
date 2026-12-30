import json, sys
from sklearn.metrics import cohen_kappa_score
rows = json.load(open(sys.argv[1]))["items"]
a = [r["a"] for r in rows]
b = [r["b"] for r in rows]
raw = sum(x == y for x, y in zip(a, b)) / len(a)
print(f"raw agreement {raw:.2f}")
print(f"kappa {cohen_kappa_score(a, b):.2f}")
for r in rows:
    if r["a"] != r["b"]:
        print(r["id"], "A:", r["a"], "B:", r["b"])
