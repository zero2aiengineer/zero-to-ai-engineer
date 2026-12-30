"""Bookshop Helper search for RAG #11: the Terms of sale page cut into
60-word chunks (as in RAG #6), searched with BM25 (rank_bm25) and with
embeddings (sentence-transformers/all-MiniLM-L6-v2, cosine similarity)."""
import re
from pathlib import Path
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer
from split import by_size

HERE = Path(__file__).parent
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
terms = (HERE / "terms-of-sale.md").read_text().split("---", 2)[2].strip()
parts = by_size(terms, 60)          # 17 chunks: terms#0 .. terms#16
LAST = {}                           # id -> text of the last index searched


def words(text):
    return re.findall(r"\w+(?:-\w+)*", text.lower())


def _rank(scores, chunks, k, nd):
    LAST.clear()
    LAST.update((f"terms#{i}", c) for i, c in enumerate(chunks))
    top = sorted(range(len(chunks)), key=lambda i: -scores[i])[:k]
    return [(f"terms#{i}", round(float(scores[i]), nd)) for i in top]


def bm25(question, chunks, k=2):
    """Keyword search: BM25 scores over lower-cased words."""
    index = BM25Okapi([words(c) for c in chunks])
    return _rank(index.get_scores(words(question)), chunks, k, 2)


def embed(question, chunks, k=2):
    """Semantic search: cosine similarity of unit vectors."""
    vecs = model.encode(list(chunks), normalize_embeddings=True)
    q = model.encode(question, normalize_embeddings=True)
    return _rank(vecs @ q, chunks, k, 3)


def rank_of(gold, hits):
    """1-based position of chunk `gold` in a full ranking."""
    return [h[0] for h in hits].index(f"terms#{gold}") + 1
