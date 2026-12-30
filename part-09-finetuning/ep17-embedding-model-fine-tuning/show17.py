"""Print every on-screen table for episode 17 (baseline, moves, epoch losses, general similarity, leakage)."""
import json, sys, pathlib, statistics
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from sentence_transformers import SentenceTransformer
from common17 import BASE, HERE, load_pages, split17, ep09, ranks, metrics
pages = load_pages(); train, test = split17(); easy = ep09()
b = SentenceTransformer(BASE, device="cpu"); t = SentenceTransformer(str(HERE / "tuned17"), device="cpu")
R = json.load(open(HERE / "tuned17.json"))
print("== sizes", len(pages), "pages;", len(train), "train;", len(test), "test;", len(easy), "ep09")
print("== overlap", len({q for q, _ in train} & {q for q, _ in test}))
# leakage: nearest train question for each test question, base model
import torch
Et = b.encode([q for q, _ in train], normalize_embeddings=True, convert_to_tensor=True)
Es = b.encode([q for q, _ in test], normalize_embeddings=True, convert_to_tensor=True)
S = Es @ Et.T; mx, ix = S.max(1)
o = mx.argsort(descending=True)[:3]
for i in o.tolist(): print("== near", round(float(mx[i]), 3), "|", test[i][0], "|", train[ix[i]][0])
print("== median nearest", round(float(mx.median()), 3))
for name, items in [("test", test), ("ep09", easy), ("train", train)]:
    print("==", name, "before", metrics(ranks(b, pages, items)), "after", metrics(ranks(t, pages, items)))
rb, ra = ranks(b, pages, test), ranks(t, pages, test)
print("== test misses before")
for x in rb:
    if x["rank"] > 1: print(x["rank"], x["page"], x["top3"], x["q"])
print("== moves (test)")
up = sum(a["rank"] < c["rank"] for a, c in zip(ra, rb)); down = sum(a["rank"] > c["rank"] for a, c in zip(ra, rb))
print("better", up, "worse", down, "same", len(rb) - up - down)
for a, c in zip(ra, rb):
    if a["rank"] != c["rank"]: print(c["rank"], "->", a["rank"], a["page"], "| before top3", c["top3"], "| after top3", a["top3"], "|", a["q"], c["score"], a["score"])
eb, ea = ranks(b, pages, easy), ranks(t, pages, easy)
print("== moves (ep09)")
for a, c in zip(ea, eb):
    if a["rank"] != c["rank"]: print(c["rank"], "->", a["rank"], a["page"], c["top3"], a["top3"], "|", a["q"])
print("== epoch losses (mean of steps)")
for e in range(1, R["epochs"] + 1):
    xs = [l for s, ep, l in R["log"] if e - 1 < ep <= e + 1e-9]
    print(e, round(statistics.mean(xs), 3), len(xs))
print("== secs", R["secs"])
pairs = [("A man is playing a guitar.", "Someone is playing music."),
         ("The cat sleeps on the sofa.", "A kitten naps on the couch."),
         ("It is raining in Paris.", "The weather in France is wet."),
         ("The train was late again.", "Bananas are rich in potassium."),
         ("She cooked pasta for dinner.", "The stock market fell today.")]
print("== general similarity (cosine)")
for x, y in pairs:
    eb_ = b.encode([x, y], normalize_embeddings=True); et_ = t.encode([x, y], normalize_embeddings=True)
    print(round(float(eb_[0] @ eb_[1]), 3), round(float(et_[0] @ et_[1]), 3), "|", x, "|", y)
