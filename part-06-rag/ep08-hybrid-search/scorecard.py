import json, os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hybrid.py")).read())
qs = [json.loads(l) for l in open("questions.jsonl")]
for name, search in [("keyword", keyword), ("meaning", meaning), ("hybrid", hybrid)]:
    r = [rank(search(d["question"]), d["gold"][0]) for d in qs]
    top3 = sum(x <= 3 for x in r)
    first = sum(x == 1 for x in r)
    print(f"{name:8} recall@3 {top3}/12  first {first}/12")
