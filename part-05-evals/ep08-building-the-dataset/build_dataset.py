import json, random
load = lambda p: [json.loads(l) for l in open(p)]
rows = (load("real.jsonl") + load("hard.jsonl")
        + load("synthetic.jsonl"))
random.Random(8).shuffle(rows)
dev, held_out = [], []
for t in sorted({c["type"] for c in rows}):
    group = [c for c in rows if c["type"] == t]
    cut = round(len(group) * 0.7)
    dev += group[:cut]; held_out += group[cut:]
for name, part in [("dev", dev),
                   ("held_out", held_out)]:
    with open(f"{name}.jsonl", "w") as f:
        for c in part: f.write(json.dumps(c) + "\n")
    print(name, len(part))
