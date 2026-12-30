import json, re, sys
cases = [json.loads(line)
         for line in open("cases.jsonl")]
replies = json.load(open(sys.argv[1]))
def right_fact(c, r):
    return c["must_include"] in r
def short(c, r):
    return len(r.split()) < 120
def no_status(c, r):
    return not re.search(r"order \d+ (is|was)", r)
for check in [right_fact, short, no_status]:
    bad = [c["id"] for c in cases
           if not check(c, replies[c["id"]])]
    print(check.__name__, f"{10-len(bad)}/10", bad)
