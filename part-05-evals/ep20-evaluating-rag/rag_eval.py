import json
rel = json.load(open("relevant.json"))
top = json.load(open("retrieved.json"))
cl = json.load(open("claims.json"))
ids = [c for c in rel if c[0] == "c"]
for k in (1, 2, 3):
    r = [len(set(top[c][:k]) & set(rel[c]))
         / len(rel[c]) for c in ids if rel[c]]
    print(f"recall@{k} {sum(r) / len(r):.2f}")
f = [sum(s for _, s in cl[c]) / len(cl[c])
     for c in ids]
print(f"faithfulness {sum(f) / len(f):.2f}")
