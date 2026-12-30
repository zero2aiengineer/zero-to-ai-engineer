import json

cases = [json.loads(l) for l in open("cases.jsonl")]
replies = json.load(open("replies_v1.json"))
labels = [json.loads(l) for l in open("labels_ep26.jsonl")]

check = {c["id"]: c["must_include"] in replies[c["id"]]
         for c in cases}
agree = sum(check[l["id"]] == (l["label"] == "pass")
            for l in labels)
print(f"agree with labels: {agree}/{len(labels)}")
