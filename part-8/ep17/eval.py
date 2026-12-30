"""Part 5's eval loop, run against the live helper (Production #17)."""
import json
from client import post


def run(path):
    cases = [json.loads(l) for l in open(path)]
    failed = []
    for c in cases:
        r = post("/ask", session="eval-" + c["id"],
                 question=c["question"])[1]
        if c["must_include"] not in r["reply"]:
            failed.append(c["id"])
    ok = len(cases) - len(failed)
    print(f"pass rate: {ok}/{len(cases)}"
          f" = {ok / len(cases):.0%}")
    print("failed:", failed)
