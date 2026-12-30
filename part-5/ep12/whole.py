import json
from check import passes
from judge import judge, parse

cases = [json.loads(l) for l in open("cases.jsonl")]
R = json.load(open("replies_ep12.json"))
v = [parse(judge(c, R[c["id"]])) for c in cases]
code = [passes(c, R[c["id"]]) for c in cases]
print("judge:", v.count("PASS"), "pass,",
      v.count("FAIL"), "fail,",
      v.count(None), "unparsed")
rate = v.count("PASS") / len(v)
print(f"judge pass rate: {rate:.0%}")
print(f"code pass rate: {sum(code)/len(code):.0%}")
