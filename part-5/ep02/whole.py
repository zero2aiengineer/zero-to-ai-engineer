import json
cases = [json.loads(l) for l in open("cases.jsonl")]
def passed(case, r):
    return case["must_include"] in r[case["id"]]
def score(r):
    return sum(passed(c, r) for c in cases)
def fails(r):
    return [c["id"] for c in cases
            if not passed(c, r)]

v1 = json.load(open("replies_v1.json"))
v2 = json.load(open("replies_v2.json"))
print(score(v1), score(v2))
print(fails(v1), fails(v2))
