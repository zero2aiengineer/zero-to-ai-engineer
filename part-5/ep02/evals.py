"""Episode 2: why "it looks fine" fails. Scores saved example replies
with one must-include check per case. Runs locally; no API calls."""
import json

cases = [json.loads(l) for l in open("cases.jsonl")]


def passed(case, r):
    return case["must_include"] in r[case["id"]]


def score(r):
    return sum(passed(c, r) for c in cases)


def fails(r):
    return [c["id"] for c in cases
            if not passed(c, r)]
