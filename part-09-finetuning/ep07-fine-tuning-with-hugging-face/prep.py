"""Write train / validation / test JSONL files for the Trainer.
Test = episode 2's held-out templates (54 messages). Validation = 1 more template per label, taken from train."""
import json, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collections import Counter
from data import load, template

rows, uniq, train, test = load()                 # same dedupe and test split as episode 2
rng = random.Random(9)
val_t = set()
for lab in sorted({r["label"] for r in train}):
    ts = sorted({template(r["text"]) for r in train if r["label"] == lab})
    val_t.add(rng.choice(ts))
val = [r for r in train if template(r["text"]) in val_t]
train = [r for r in train if template(r["text"]) not in val_t]

for name, part in [("train", train), ("validation", val), ("test", test)]:
    with open(f"{name}.jsonl", "w") as f:
        for r in part:
            f.write(json.dumps({"text": r["text"], "label": r["label"]}) + "\n")
    print(name, len(part), sorted(Counter(r["label"] for r in part).items()))
t = lambda p: {template(r["text"]) for r in p}
print("shared templates:", len(t(train) & t(val)), len(t(train) & t(test)), len(t(val) & t(test)))
