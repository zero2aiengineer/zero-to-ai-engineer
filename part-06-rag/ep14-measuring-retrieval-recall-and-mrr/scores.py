import os, sys
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
from search import keyword, meaning
from metrics import load, rank, recall_at_k, rr, mean
qs = load()
for name, search in [("keyword", keyword), ("meaning", meaning)]:
    res = [search(d["question"]) for d in qs]
    gold = [d["gold"] for d in qs]
    print(name, "ranks", [rank(r, g) for r, g in zip(res, gold)])
    for k in (1, 3, 5, 10):
        print(f"  recall@{k}", round(mean([recall_at_k(r, g, k) for r, g in zip(res, gold)]), 3))
    print("  MRR", round(mean([rr(r, g) for r, g in zip(res, gold)]), 3))
    for d, r in zip(qs, res):
        x = rank(r, d["gold"])
        if x != 1:
            print("  miss", d["id"], x, "first:", r[0], "|", d["question"])
