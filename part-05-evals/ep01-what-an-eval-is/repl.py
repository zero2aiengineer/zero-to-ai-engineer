import json, code
cases = [json.loads(line) for line in open("cases.jsonl")]
replies = json.load(open("replies_v1.json"))
def passes(case, reply):
    return case["must_include"] in reply
for e in ['len(cases)', 'cases[1]["question"]', 'cases[1]["must_include"]', 'replies["c02"]',
          'passes(cases[0], replies["c01"])', 'passes(cases[1], replies["c02"])', 'replies["c10"]',
          '"cannot be returned" in "Ebooks cannot be returned."', '"30 days" in "30 Days"']:
    print(">>>", e); print(repr(eval(e)))
