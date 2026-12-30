import json, os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hybrid.py")).read())
print("q    keyword meaning hybrid")
for l in open("questions.jsonl"):
    d = json.loads(l); q, g = d["question"], d["gold"][0]
    print(d["id"], f'{rank(keyword(q), g):7} {rank(meaning(q), g):7} {rank(hybrid(q), g):6}')
