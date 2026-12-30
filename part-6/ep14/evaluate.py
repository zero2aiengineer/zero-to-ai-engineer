import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# --- the 15 lines shown on screen ---
from search import keyword, meaning
from metrics import load, recall_at_k, rr, mean
qs = load("questions.jsonl")       # 12 labelled
def evaluate(search, ks=(1, 3, 5)):
    runs = [(search(d["question"]), d["gold"])
            for d in qs]
    row = [mean([recall_at_k(r, g, k)
                 for r, g in runs]) for k in ks]
    row.append(mean([rr(r, g) for r, g in runs]))
    return row
print("         recall@1 recall@3 recall@5   MRR")
for name, search in [("keyword", keyword),
                     ("meaning", meaning)]:
    row = evaluate(search)
    print(f"{name:8}", *(f"{x:8.3f}" for x in row))
