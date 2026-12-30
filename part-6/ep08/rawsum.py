import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hybrid.py")).read())
import json
for q in ["How long does delivery to Spain take?", "Card declined, what now?"]:
    s = keyword_scores(q) + meaning_scores(q)
    print(q, ranked(s)[:5], ranked(keyword_scores(q))[:5])
qs=[json.loads(l) for l in open("questions.jsonl")]
r=[rank(ranked(keyword_scores(d["question"])+meaning_scores(d["question"])),d["gold"][0]) for d in qs]
print("raw sum recall@3", sum(x<=3 for x in r), "first", sum(x==1 for x in r), r)
