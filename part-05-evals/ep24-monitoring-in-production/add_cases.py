import json
# written by a person after reading the failures
new = [("orders", "my order hasn't arrived yet",
        "order number"),
       ("delivery", "how long to ship to France",
        "7-14 working days")]
cases = [json.loads(x) for x in open("cases.jsonl")]
known = {c["question"] for c in cases}
with open("cases.jsonl", "a") as f:
    for typ, q, must in new:
        if q in known: continue
        cases.append({"id": f"c{len(cases)+1:02d}",
                      "type": typ, "question": q,
                      "must_include": must})
        f.write(json.dumps(cases[-1]) + "\n")
print(len(cases), "cases")
