"""Bookshop Helper router data, prepared exactly as Part 9 did (episodes 1, 10, 20):
de-duplicate after normalising, mask order ids / book titles / countries to get a template,
split by template so no template is in both train and test. The hard set is kept for the end."""
import json, re, pathlib
from sklearn.model_selection import GroupShuffleSplit

PROJECT = pathlib.Path(__file__).resolve().parent.parent
SHARED = PROJECT.parent / "shared"
LABELS = ["orders", "returns", "delivery", "stock", "account", "other"]
BOOKS = ["the quiet garden", "maps of the sea", "python for beginners", "a year of soups",
         "the lighthouse keeper", "stars over lisbon", "small habits", "the clockmaker"]
COUNTRIES = ["france", "spain", "ireland", "germany", "canada", "japan"]

def read(name): return [json.loads(l) for l in (SHARED / name).open()]
def norm(t):
    t = re.sub(r"[^a-z0-9 -]", "", t.lower())
    return re.sub(r"^hi |thanks$", "", t).strip()
def template(t):
    t = re.sub(r"bk-\d+", "<o>", norm(t))
    for b in BOOKS: t = t.replace(b, "<b>")
    for c in COUNTRIES: t = t.replace(c, "<c>")
    return t

def load():
    """Return (rows, uniq, sets): sets maps 'train', 'test', 'hard' to lists of {text, label}."""
    rows = read("messages.jsonl")
    seen, uniq = set(), []
    for r in rows:
        k = norm(r["text"])
        if k not in seen:
            seen.add(k); uniq.append(r)
    texts = [r["text"] for r in uniq]
    groups = [template(t) for t in texts]
    tr, te = next(GroupShuffleSplit(n_splits=1, test_size=0.25, random_state=9).split(texts, groups=groups))
    sets = {"train": [uniq[i] for i in tr], "test": [uniq[i] for i in te],
            "hard": [{"text": h["text"], "label": h["label"]} for h in read("hard_test_ep10.jsonl")]}
    return rows, uniq, sets

ROWS, UNIQ, SETS = load()

def data_summary():
    tg = lambda s: {template(r["text"]) for r in SETS[s]}
    seen = {norm(r["text"]) for r in UNIQ}
    return {"rows": len(ROWS), "exact_unique": len({r["text"] for r in ROWS}), "normalised": len(UNIQ),
            "templates": len({template(r["text"]) for r in UNIQ}),
            "train": len(SETS["train"]), "test": len(SETS["test"]), "hard": len(SETS["hard"]),
            "templates_in_both": len(tg("train") & tg("test")),
            "hard_seen": sum(norm(h["text"]) in seen or template(h["text"]) in tg("train") | tg("test")
                             for h in SETS["hard"])}
