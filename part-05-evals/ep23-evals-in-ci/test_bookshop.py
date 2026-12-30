import json, os, pytest

# The rule, agreed and reviewed before any run
MUST_PASS = ["c02", "c07", "c10"]
MIN_RATE = 0.9

CASES = {c["id"]: c for c in map(json.loads,
         open("cases.jsonl"))}
REPLIES = json.load(open(os.environ["REPLIES"]))

def passes(cid):
    need = CASES[cid]["must_include"]
    return need in REPLIES[cid]

@pytest.mark.parametrize("cid", MUST_PASS)
def test_must_pass(cid):
    assert passes(cid), REPLIES[cid]

def test_pass_rate():
    rate = sum(map(passes, CASES)) / len(CASES)
    assert rate >= MIN_RATE
