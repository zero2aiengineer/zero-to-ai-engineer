import json
rel = json.load(open("relevant.json"))
top = json.load(open("retrieved.json"))
def recall_at_k(top, relevant, k):
    hits = len(set(top[:k]) & set(relevant))
    return hits / len(relevant)
ids = [c for c in rel if c[0] == "c" and rel[c]]
for k in (1, 2, 3):
    r = [recall_at_k(top[c], rel[c], k) for c in ids]
    print(f"recall@{k} {sum(r) / len(r):.2f}")
print("missed at 3:", [c for c in ids if recall_at_k(top[c], rel[c], 3) == 0])
