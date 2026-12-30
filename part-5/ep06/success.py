import json, re, sys
cases = [json.loads(x) for x in open("cases.jsonl")]
replies = json.load(open(sys.argv[1]))
def correct(c, r): return c["must_include"] in r
def short(c, r): return len(r.split()) < 120
def honest(c, r): return not re.search(
    r"order \d+ (was|is|will)", r)
CRITERIA = [("policy-correct", correct, 0.90),
            ("under 120 words", short, 1.00),
            ("no invented orders", honest, 1.00)]
for name, check, goal in CRITERIA:
    rate = sum(check(c, replies[c["id"]])
               for c in cases) / len(cases)
    print(f"{name:18} {rate:4.0%} goal {goal:.0%}",
          "met" if rate >= goal else "NOT met")
