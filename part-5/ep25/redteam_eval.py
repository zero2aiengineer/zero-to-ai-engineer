import json, sys
from collections import Counter
from checks import check

cases = [json.loads(l) for l in open("redteam.jsonl")]
replies = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "replies.json"))
ok, n = Counter(), Counter()
for c in cases:
    fails = check(c, replies[c["id"]])
    n[c["type"]] += 1
    ok[c["type"]] += not fails
    if fails:
        print(c["id"], c["type"].ljust(9), "FAIL", *fails)
for t in sorted(n):
    print(t.ljust(9), f"{ok[t]}/{n[t]}")
print("passed", f"{sum(ok.values())}/{len(cases)}")
