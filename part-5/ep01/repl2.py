import json
cases = [json.loads(line) for line in open("cases.jsonl")]
replies = json.load(open("replies_v1.json"))
def passes(case, reply):
    return case["must_include"] in reply
failed = [c["id"] for c in cases
          if not passes(c, replies[c["id"]])]
passed = len(cases) - len(failed)
for e in ['passed', 'passed / len(cases)', 'failed', 'replies["c05"]', 'cases[4]["must_include"]']:
    print(">>>", e); print(repr(eval(e)))
