"""Dedupe the 600 made-up messages and split them so no template is in both sets."""
import json, random, re, sys
from pathlib import Path
SHARED = Path(__file__).resolve().parents[1] / "shared"
sys.path.insert(0, str(SHARED))
from make_messages import BOOKS, COUNTRIES  # names only, to blank them out

def clean(s):
    s = s.lower().strip()
    s = re.sub(r"^hi, ", "", s)
    s = re.sub(r" thanks$", "", s)
    return s.rstrip("?.! ")

def template(s):
    s = clean(s)
    s = re.sub(r"bk-\d+", "{o}", s)
    for b in BOOKS: s = s.replace(b.lower(), "{b}")
    for c in COUNTRIES: s = s.replace(c.lower(), "{c}")
    return s

def load():
    rows = [json.loads(l) for l in open(SHARED / "messages.jsonl")]
    seen, uniq = set(), []
    for r in rows:
        k = clean(r["text"])
        if k not in seen:
            seen.add(k); uniq.append(r)
    rng = random.Random(9)
    test_t = set()
    for lab in sorted({r["label"] for r in rows}):
        ts = sorted({template(r["text"]) for r in uniq if r["label"] == lab})
        test_t |= set(rng.sample(ts, 2))
    train = [r for r in uniq if template(r["text"]) not in test_t]
    test = [r for r in uniq if template(r["text"]) in test_t]
    return rows, uniq, train, test

if __name__ == "__main__":
    rows, uniq, train, test = load()
    print("messages:", len(rows))
    print("after dedupe:", len(uniq))
    print("train:", len(train), "test:", len(test))
    print("shared templates:", len({template(r['text']) for r in train} & {template(r['text']) for r in test}))
    from collections import Counter
    print(sorted(Counter(r["label"] for r in test).items()))
    print(sorted({template(r["text"]) for r in test}))
