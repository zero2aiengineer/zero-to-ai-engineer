"""Episode 20, step 1: clean the data. Dedupe, group by template, split by group, add the hard set as a final test."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from collections import Counter
from data import rows, uniq, texts, y, groups, tr, te, LABELS, norm, template, SHARED
hard = [json.loads(l) for l in (SHARED / "hard_test_ep10.jsonl").open()]
print("rows", len(rows), "exact unique", len({r["text"] for r in rows}), "after normalising", len(uniq))
print("templates", len(set(groups)))
print("train", len(tr), "test", len(te), "templates in both", len({groups[i] for i in tr} & {groups[i] for i in te}))
print(f"hard {len(hard)}  seen in train or test: texts {sum(norm(h['text']) in {norm(t) for t in texts} for h in hard)},"
      f" templates {sum(template(h['text']) in set(groups) for h in hard)}")
for nm, idx in [("train", tr), ("test", te)]:
    c = Counter(LABELS[y[i]] for i in idx); print(nm, " ".join(f"{l} {c[l]}" for l in LABELS))
c = Counter(h["label"] for h in hard); print("hard", " ".join(f"{l} {c[l]}" for l in LABELS))
