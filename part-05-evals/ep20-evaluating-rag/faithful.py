import json
d = json.load(open("claims.json"))
ids = [c for c in d if c[0] == "c"]
scores = {}
for c in ids:
    ok = [supported for claim, supported in d[c]]
    scores[c] = sum(ok) / len(ok)
print("unfaithful:", [c for c in ids if scores[c] < 1])
print(f"faithfulness {sum(scores.values()) / len(ids):.2f}")
