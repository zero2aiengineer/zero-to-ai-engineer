"""Bookshop Helper's help centre (20 pages) with two real retrievers:
BM25 (rank_bm25) and embeddings (all-MiniLM-L6-v2)."""
import re
from pathlib import Path
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer

HELP = Path(__file__).parent / "help"
PAGES = {}
for f in sorted(HELP.glob("*.md")):
    _, front, body = f.read_text().split("---", 2)
    meta = dict(line.split(": ", 1) for line in front.strip().splitlines())
    PAGES[meta["id"]] = meta["title"] + ". " + body.strip()
ids = list(PAGES)
texts = list(PAGES.values())


def tok(text):
    return re.findall(r"[a-z0-9-]+", text.lower())


_bm25 = BM25Okapi([tok(t) for t in texts])
_model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
_vecs = _model.encode(texts, normalize_embeddings=True)


def _top(scores, k, nd):
    best = sorted(range(len(ids)), key=lambda i: -scores[i])[:k]
    return [(ids[i], round(float(scores[i]), nd)) for i in best]


def bm25(q, k=2):
    """Keyword search: BM25 scores, best k pages."""
    return _top(_bm25.get_scores(tok(q)), k, 2)


def embed(q, k=2):
    """Semantic search: cosine similarity, best k pages."""
    return _top(_vecs @ _model.encode(q, normalize_embeddings=True), k, 3)


def rank_of(page, hits):
    return [p for p, _ in hits].index(page) + 1
