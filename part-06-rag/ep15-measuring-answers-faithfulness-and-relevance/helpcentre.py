"""Load the public, current help pages and search them with embeddings."""
import pathlib
from sentence_transformers import SentenceTransformer

pages = {}
for f in sorted(pathlib.Path("help").glob("*.md")):
    _, fm, body = f.read_text().split("---", 2)
    meta = dict(l.split(": ", 1) for l in fm.strip().splitlines())
    if meta.get("status") == "archived" or meta["audience"] != "public":
        continue  # filters, as in RAG #7
    pages[f.stem] = body.strip()

model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
ids = list(pages)
vecs = model.encode([pages[i] for i in ids], normalize_embeddings=True)

def embed(texts):
    return model.encode(texts, normalize_embeddings=True)

def search(q, k=2):
    s = vecs @ embed(q)
    return [(ids[j], round(float(s[j]), 3)) for j in s.argsort()[::-1][:k]]
