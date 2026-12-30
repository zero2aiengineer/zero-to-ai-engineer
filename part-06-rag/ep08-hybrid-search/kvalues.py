import json, os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hybrid.py")).read())
qs = [json.loads(l) for l in open("questions.jsonl")]
for k in [1, 2, 10, 60, 100]:
    r = [rank(hybrid(d["question"], k=k), d["gold"][0]) for d in qs]
    print(f"k={k:<3} recall@3 {sum(x <= 3 for x in r)}/12  first {sum(x == 1 for x in r)}/12")
