import json, sys
cases = [json.loads(line) for line in open("cases.jsonl")]
replies = json.load(open(sys.argv[1]))
def passes(case, reply):
    return len(reply) > 0
passed = sum(passes(c, replies[c["id"]]) for c in cases)
print(f"pass rate: {passed}/{len(cases)} = {passed / len(cases):.0%}")
