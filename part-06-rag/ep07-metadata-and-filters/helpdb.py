"""Bookshop Helper's help pages in a local Qdrant collection, with metadata.

Embeddings: all-MiniLM-L6-v2 (sentence-transformers, 384 numbers per text).
Vector DB: qdrant-client in local mode (":memory:"), no server, no key.
"""
import os
from pathlib import Path
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from qdrant_client.models import (VectorParams, Distance, PointStruct, Filter,
                                  FieldCondition, MatchValue, MatchAny, DatetimeRange)
import anthropic

MODEL = os.environ["MODEL"]       # pick a current model ID from the provider's models page
client = anthropic.Anthropic()    # key from ANTHROPIC_API_KEY; here a local stub


def load_pages(folder="help"):
    pages = []
    for f in sorted(Path(folder).glob("*.md")):
        _, front, body = f.read_text().split("---", 2)
        p = dict(line.split(": ", 1) for line in front.strip().splitlines())
        p.setdefault("status", "current")
        p["updated"] += "T00:00:00Z"          # RFC 3339 for Qdrant's DatetimeRange
        p["text"] = p["title"] + ". " + body.strip()
        pages.append(p)
    return pages


model = SentenceTransformer("all-MiniLM-L6-v2")


def embed(text):
    return model.encode(text, normalize_embeddings=True).tolist()


db = QdrantClient(":memory:")
db.create_collection("help", vectors_config=VectorParams(size=384, distance=Distance.COSINE))
pages = load_pages()
text = {p["id"]: p["text"] for p in pages}
points = [PointStruct(
    id=n, vector=embed(p["text"]),
    payload={"id": p["id"],
             "updated": p["updated"],
             "audience": p["audience"],
             "status": p["status"]})
    for n, p in enumerate(pages)]
db.upsert("help", points)


def search(q, flt=None, k=3):
    hits = db.query_points("help", query=embed(q),
                           query_filter=flt, limit=k).points
    return [(h.payload["id"], round(h.score, 3)) for h in hits]


def top(q, flt=None, k=3):
    for i, s in search(q, flt, k):
        print(f"{s:.3f}", i)


def augment(q, ids):
    pages_txt = "\n".join(f"[{i}] {text[i]}" for i in ids)
    return ("Answer only from these help pages.\n" + pages_txt +
            "\nQuestion: " + q)


def generate(prompt):
    msg = client.messages.create(model=MODEL, max_tokens=200,
                                 messages=[{"role": "user", "content": prompt}])
    return msg.content[0].text


def ask(q, flt=None, k=2):
    ids = [i for i, s in search(q, flt, k)]
    print("pages:", ids)
    print("answer:", generate(augment(q, ids)))
