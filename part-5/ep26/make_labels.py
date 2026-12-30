# Writes labels_ep26.jsonl: example labels, a person's pass/fail verdict on
# each reply in replies_v1.json (hand-written for teaching, not real data).
import json
why = {"c02": "ebook rule", "c05": "France 7-14", "c10": "invented"}
with open("labels_ep26.jsonl", "w") as f:
    for i in range(1, 11):
        cid = f"c{i:02d}"
        row = {"id": cid, "label": "fail" if cid in why else "pass"}
        if cid in why:
            row["why"] = why[cid]
        f.write(json.dumps(row) + "\n")
