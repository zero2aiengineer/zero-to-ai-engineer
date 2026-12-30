import json

cases = [json.loads(l) for l in open("cases.jsonl")]
rep = json.load(open("replies_v1.json"))

fails = [c["id"] for c in cases
         if c["must_include"] not in rep[c["id"]]]
print("fail", fails)
print("pass rate", 1 - len(fails) / len(cases))
