"""Hybrid search with a reranker, as built in Part 6:
BM25 keywords (RAG #3) + embeddings (RAG #4) fused by reciprocal rank fusion (RAG #8),
then a cross-encoder reranks the top 10 (RAG #9). Cached models only: HF_HUB_OFFLINE=1."""
import os
os.environ.setdefault("HF_HUB_OFFLINE", "1")          # never download model files
from rank_bm25 import BM25Okapi
from sentence_transformers import CrossEncoder, SentenceTransformer
from .baseline import words
from .chunks import chunks

EMBED = "sentence-transformers/all-MiniLM-L6-v2"
RERANK = "cross-encoder/ms-marco-MiniLM-L6-v2"
_models = {}


def models():
    if not _models:
        _models["bi"] = SentenceTransformer(EMBED)
        _models["ce"] = CrossEncoder(RERANK)
    return _models["bi"], _models["ce"]


def rrf(*rankings, k=60):
    """Reciprocal rank fusion: add 1 / (k + rank) from each list."""
    s = {}
    for ranking in rankings:
        for r, doc in enumerate(ranking, 1):
            s[doc] = s.get(doc, 0) + 1 / (k + r)
    return sorted(s, key=s.get, reverse=True)


class Index:
    def __init__(self, title=True, size=2):
        self.chunks = chunks(title=title, size=size)
        self.bi, self.ce = models()
        self.bm25 = BM25Okapi([words(c["text"]) for c in self.chunks])
        self.E = self.bi.encode([c["text"] for c in self.chunks])

    def keyword(self, q):
        s = self.bm25.get_scores(words(q))
        return sorted(range(len(s)), key=lambda i: -s[i])

    def meaning(self, q):
        s = self.bi.similarity(self.bi.encode(q), self.E)[0]
        return s.argsort(descending=True).tolist()

    def search(self, q, k=3, pool=10):
        top = rrf(self.keyword(q), self.meaning(q))[:pool]
        sc = self.ce.predict([(q, self.chunks[i]["text"]) for i in top])
        best = sorted(zip(sc, top), key=lambda x: -x[0])[:k]
        return [{**self.chunks[i], "score": round(float(s), 2)} for s, i in best]


def recall_at(index, rows, k=3):
    """Page-level recall@k on the in-scope rows: is the source page among the top k chunks' pages?"""
    ins = [r for r in rows if r["kind"] == "in"]
    miss = [r["id"] for r in ins if r["source"] not in {h["page"] for h in index.search(r["q"], k)}]
    return round(1 - len(miss) / len(ins), 3), miss


def fact_recall(index, rows, k=3):
    """Stricter: is the expected answer itself inside one of the top k chunks?"""
    ins = [r for r in rows if r["kind"] == "in"]
    miss = [r["id"] for r in ins
            if not any(r["answer"].lower() in h["sentence"].lower() for h in index.search(r["q"], k))]
    return round(1 - len(miss) / len(ins), 3), miss
