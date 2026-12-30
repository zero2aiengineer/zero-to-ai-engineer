# The Bookshop Helper eval, split into its four parts.
import json

# 1. Dataset: fixed questions, each with a target
cases = [json.loads(line) for line in open("cases.jsonl")]

# 2. System under test. ask() would call the model; here it returns
#    saved example replies (hand-written, not from a real model).
REPLIES = json.load(open("replies_v1.json"))
def ask(case):
    return REPLIES[case["id"]]

# 3. Check: one pass/fail rule per case
def check(reply, case):
    return case["must_include"] in reply
