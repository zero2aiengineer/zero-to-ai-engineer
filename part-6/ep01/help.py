"""Load the Bookshop Helper help centre and search it with BM25."""
import re
from pathlib import Path
from rank_bm25 import BM25Okapi

HELP = Path(__file__).parent / "help"


def load(folder=HELP):
    """Read each page: front matter (id, title, updated...) plus text."""
    pages = {}
    for f in sorted(folder.glob("*.md")):
        _, head, body = f.read_text().split("---", 2)
        meta = dict(line.split(": ", 1) for line in head.strip().splitlines())
        meta["text"] = body.strip()
        pages[meta["id"]] = meta
    return pages


def words(text):
    return re.findall(r"[a-z0-9]+", text.lower())


pages = load()
ids = list(pages)
texts = [p["title"] + " " + p["text"] for p in pages.values()]
bm25 = BM25Okapi([words(t) for t in texts])


def search(query, k=2):
    """Return the k best (page id, BM25 score) pairs."""
    scores = bm25.get_scores(words(query))
    top = sorted(zip(ids, scores), key=lambda p: -p[1])[:k]
    return [(i, round(float(s), 2)) for i, s in top]
