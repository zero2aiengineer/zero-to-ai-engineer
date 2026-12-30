"""Turn two bad traces from the week into eval cases (Production #17).
The must_include phrases were written by a person after reading the traces.
Writes cases_ep17.jsonl = Part 5's ten cases (copied, unchanged) + two new."""
import json

NEW = [
    {"id": "c11", "type": "returns", "from": "wk-00942",
     "question": "Can I send back a book I bought?",
     "must_include": "30 days"},
    {"id": "c12", "type": "returns", "from": "wk-01007",
     "question": "How do I send this paperback back?",
     "must_include": "free returns label"},
]
with open("cases_ep17.jsonl", "w") as out:
    out.write(open("cases.jsonl").read())
    for c in NEW:
        out.write(json.dumps(c) + "\n")
print("cases:", sum(1 for _ in open("cases_ep17.jsonl")))
