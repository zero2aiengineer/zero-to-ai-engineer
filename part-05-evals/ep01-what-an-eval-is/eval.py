import json, sys

cases = [json.loads(line)
         for line in open("cases.jsonl")]
replies = json.load(open(sys.argv[1]))

def passes(case, reply):
    return case["must_include"] in reply

failed = [c["id"] for c in cases
          if not passes(c, replies[c["id"]])]
passed = len(cases) - len(failed)
print(f"pass rate: {passed}/{len(cases)}"
      f" = {passed / len(cases):.0%}")
print("failed:", failed)
