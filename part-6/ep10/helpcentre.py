"""Bookshop Helper's help centre, with two real retrievers:
BM25 (rank_bm25) and embeddings (all-MiniLM-L6-v2)."""
import re
from pathlib import Path
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer

HELP = Path(__file__).parent / "help"
pages = []
for f in sorted(HELP.glob("*.md")):
    _, front, body = f.read_text().split("---", 2)
    meta = dict(line.split(": ", 1) for line in front.strip().splitlines())
    pages.append((meta["id"], meta["title"] + ". " + body.strip()))
ids = [p[0] for p in pages]
texts = [p[1] for p in pages]


def tok(text):
    return re.findall(r"[a-z0-9-]+", text.lower())


bm25 = BM25Okapi([tok(t) for t in texts])
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
page_vecs = model.encode(texts, normalize_embeddings=True)


def embed(text):
    return model.encode(text, normalize_embeddings=True)


def top(scores, k, nd):
    best = scores.argsort()[::-1][:k]
    return [(ids[i], round(float(scores[i]), nd)) for i in best]


def search(query, k=3):
    """Embeddings: rank pages by cosine similarity."""
    return top(page_vecs @ embed(query), k, 3)


def search_vec(vec, k=3):
    """Search with a vector you built yourself."""
    return top(page_vecs @ vec, k, 3)


def bm25_search(query, k=3):
    return top(bm25.get_scores(tok(query)), k, 2)


def show(query, k=3):
    for page, score in search(query, k):
        print(page, score)


def show_vec(vec, k=3):
    for page, score in search_vec(vec, k):
        print(page, score)


def bm25_show(query, k=3):
    for page, score in bm25_search(query, k):
        print(page, score)
