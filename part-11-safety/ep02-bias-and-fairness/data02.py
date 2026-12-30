"""Shared loader for episode 2: made-up messages in two made-up wording groups, cached MiniLM embeddings."""
import os, json, re, pathlib
os.environ["HF_HUB_OFFLINE"] = "1"
import numpy as np
SHARED = pathlib.Path(__file__).resolve().parents[1] / "shared"
rows = [json.loads(l) for l in (SHARED / "messages_style_ep02.jsonl").open()]
LABELS = ["orders", "returns", "delivery", "stock", "account", "other"]
R = LABELS.index("returns")                         # the refund queue = the 'positive' outcome
BOOKS = ["the quiet garden", "maps of the sea", "python for beginners", "a year of soups",
         "the lighthouse keeper", "stars over lisbon", "small habits", "the clockmaker"]
COUNTRIES = ["france", "spain", "ireland", "germany", "canada", "japan"]
def template(t):                                    # Part 9's template key (split by template)
    t = re.sub(r"[^a-z0-9 -]", "", t.lower()); t = re.sub(r"^hi |thanks$", "", t).strip()
    t = re.sub(r"bk-\d+", "<o>", t)
    for b in BOOKS: t = t.replace(b, "<b>")
    for c in COUNTRIES: t = t.replace(c, "<c>")
    return t
A = [r for r in rows if r["group"] == "A"]; B = [r for r in rows if r["group"] == "B"]   # paired, same order
y = np.array([LABELS.index(r["label"]) for r in A])
groups = [template(r["text"]) for r in A]
def embed():
    from sentence_transformers import SentenceTransformer
    enc = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", device="cpu")
    return enc.encode([r["text"] for r in A]), enc.encode([r["text"] for r in B])
