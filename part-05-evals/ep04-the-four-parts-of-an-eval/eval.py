import json
# 1 dataset
cases = [json.loads(l) for l in open("cases.jsonl")]
# 2 system under test (saved example replies)
REPLIES = json.load(open("replies_v1.json"))
def ask(case): return REPLIES[case["id"]]
# 3 check
def check(reply, case):
    return case["must_include"] in reply
# 4 report
results = {c["id"]: check(ask(c), c)
           for c in cases}
passed = sum(results.values())
print(f"pass rate {passed}/{len(cases)}")
print([k for k, ok in results.items() if not ok])
