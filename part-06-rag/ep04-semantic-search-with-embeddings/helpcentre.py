"""Load the Bookshop Helper help pages and a BM25 keyword index."""
import re
from pathlib import Path
from rank_bm25 import BM25Okapi


def load_pages(folder=Path(__file__).parent.parent / "shared" / "help"):
    pages = []
    for f in sorted(Path(folder).glob("*.md")):
        _, front, body = f.read_text().split("---", 2)
        meta = dict(line.split(": ", 1) for line in front.strip().splitlines())
        pages.append({"id": meta["id"], "text": meta["title"] + ". " + body.strip()})
    return pages


def tok(text):
    return re.findall(r"[a-z0-9-]+", text.lower())


pages = load_pages()
ids = [p["id"] for p in pages]
texts = [p["text"] for p in pages]
bm25 = BM25Okapi([tok(t) for t in texts])


def bm25_search(query, k=3):
    s = bm25.get_scores(tok(query))
    top = sorted(range(len(ids)), key=lambda i: -s[i])[:k]
    return [(ids[i], round(float(s[i]), 2)) for i in top]
