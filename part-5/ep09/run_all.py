# Runs every code check on the saved example replies and extractions.
import json, re, timeit
from checks import exact, matches, form_errors, subtotal_ok, short
from schema import SCHEMA

cases = [json.loads(line) for line in open("cases.jsonl")]
replies = {k: v for k, v in json.load(open("replies_v1.json")).items() if not k.startswith("_")}
extra = json.load(open("replies_ep09.json"))
topics = extra["topics"]
x = {k: v for k, v in json.load(open("extractions_ep09.json")).items() if not k.startswith("_")}
BAN = r"\b(yesterday|today|tomorrow)\b"

def run():
    res = {}
    res["topic (exact)"] = {c["id"]: exact(topics[c["id"]], c["type"]) for c in cases}
    res["no invented (re)"] = {k: not matches(r, BAN) for k, r in replies.items()}
    forms, schema_ok = {}, {}
    for k, text in x.items():
        try:
            schema_ok[k] = form_errors(text, SCHEMA) == []
        except json.JSONDecodeError:
            schema_ok[k] = False
        if schema_ok[k]:
            forms[k] = json.loads(text)
    res["form (schema)"] = schema_ok
    res["subtotal (isclose)"] = {k: subtotal_ok(f) for k, f in forms.items()}
    texts = dict(replies, long_c07=extra["long_c07"])
    res["length (< 120)"] = {k: short(t) for k, t in texts.items()}
    return res

res = run()
for name, r in res.items():
    failed = [k for k, ok in r.items() if not ok]
    score = f"{sum(r.values())}/{len(r)}"
    print(f"{name:<19}{score:<7}failed {failed}")
n = 1000
sec = timeit.timeit(run, number=n) / n
print(f"time for all checks: {sec * 1000:.2f} ms")
print("same result twice:", run() == run())
