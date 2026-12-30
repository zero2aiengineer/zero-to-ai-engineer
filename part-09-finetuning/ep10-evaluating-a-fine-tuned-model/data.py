"""Bookshop Helper router data: dedupe, templates, split by template (same as episode 1)."""
import json, re, pathlib
from sklearn.model_selection import GroupShuffleSplit

SHARED = pathlib.Path(__file__).resolve().parents[1] / "shared"
rows = [json.loads(l) for l in (SHARED / "messages.jsonl").open()]
LABELS = ["orders", "returns", "delivery", "stock", "account", "other"]

def norm(t):
    t = re.sub(r"[^a-z0-9 -]", "", t.lower())
    return re.sub(r"^hi |thanks$", "", t).strip()

BOOKS = ["the quiet garden", "maps of the sea", "python for beginners", "a year of soups",
         "the lighthouse keeper", "stars over lisbon", "small habits", "the clockmaker"]
COUNTRIES = ["france", "spain", "ireland", "germany", "canada", "japan"]

def template(t):
    t = re.sub(r"bk-\d+", "<o>", norm(t))
    for b in BOOKS: t = t.replace(b, "<b>")
    for c in COUNTRIES: t = t.replace(c, "<c>")
    return t

seen, uniq = set(), []
for r in rows:
    k = norm(r["text"])
    if k not in seen:
        seen.add(k); uniq.append(r)
texts = [r["text"] for r in uniq]
y = [LABELS.index(r["label"]) for r in uniq]
groups = [template(t) for t in texts]
tr, te = next(GroupShuffleSplit(n_splits=1, test_size=0.25, random_state=9).split(texts, y, groups))
