"""Bookshop Helper pages and vector search for RAG #18 (runs for real).

Archived and staff pages are filtered out first (RAG #7), leaving 18.
Embeddings: all-MiniLM-L6-v2 via sentence-transformers; pages ranked by
cosine similarity (dot product of normalised vectors).
"""
from pathlib import Path
from sentence_transformers import SentenceTransformer


def load_pages(folder="help"):
    pages = {}
    for f in sorted(Path(folder).glob("*.md")):
        _, front, body = f.read_text().split("---", 2)
        p = dict(l.split(": ", 1) for l in front.strip().splitlines())
        if p.get("status") == "archived" or p["audience"] != "public":
            continue
        pages[p["id"]] = p["title"] + ". " + " ".join(body.split())
    return pages


text = load_pages()
ids = list(text)
model = SentenceTransformer("all-MiniLM-L6-v2")
vecs = model.encode([text[i] for i in ids], normalize_embeddings=True)


def search(q, k=3):
    qv = model.encode(q, normalize_embeddings=True)
    scores = vecs @ qv
    best = sorted(zip(ids, scores), key=lambda x: -x[1])[:k]
    return [(i, round(float(s), 3)) for i, s in best]


def top(q, k=3):
    for i, s in search(q, k):
        print(f"{s:.3f}", i)
