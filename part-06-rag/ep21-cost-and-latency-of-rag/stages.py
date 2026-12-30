"""Bookshop Helper's RAG stages, each one timed on this machine.
Local, one machine (run on the CPU): your times will differ."""
import json
import time
from statistics import median
import sentence_transformers as st
from help import pages, ids, texts, bm25, words
from tokens import count
from bot import build
from cost import ANSWER_MS

bi = st.SentenceTransformer("all-MiniLM-L6-v2", device="cpu")
ce = st.CrossEncoder("cross-encoder/ms-marco-MiniLM-L6-v2", device="cpu")
E = bi.encode(texts)  # the index: every page, embedded once
qs = [json.loads(line) for line in open("questions.jsonl")]


def timed(f):
    t0 = time.perf_counter(); f()
    return time.perf_counter() - t0


def ms(f, runs=20):
    for _ in range(3): f()  # warm-up runs
    t = [timed(f) for _ in range(runs)]
    return round(median(t) * 1000, 2)  # ms


def embed_pages():
    return bi.encode(texts)


def embed_query(q):
    return bi.encode(q)


def vector_search(v, k=10):
    return bi.similarity(v, E)[0].argsort(descending=True)[:k].tolist()


def keyword(q, k=10):
    s = bm25.get_scores(words(q))
    return sorted(range(len(s)), key=lambda i: -s[i])[:k]


def rerank(q, top, model=ce):
    sc = model.predict([(q, texts[i]) for i in top])
    return [i for _, i in sorted(zip(sc.tolist(), top), reverse=True)]


def retrieve(q, k=2):
    """Embed the question, search the top 10, rerank, keep k pages."""
    return rerank(q, vector_search(embed_query(q)))[:k]


def docs(q, k=2):
    return [pages[ids[i]] for i in retrieve(q, k)]


def prompt_tokens(q, k=2):
    return count(build(q, docs(q, k)))


def show(q, k=2):
    """Print milliseconds per stage for one question."""
    v = embed_query(q)
    top = vector_search(v)
    text = build(q, docs(q, k))
    rows = [("embed query", ms(lambda: embed_query(q))),
            ("vector search", ms(lambda: vector_search(v))),
            ("BM25", ms(lambda: keyword(q))),
            ("rerank 10", ms(lambda: rerank(q, top))),
            ("count tokens", ms(lambda: count(text))),
            ("retrieve()", ms(lambda: retrieve(q, k)))]
    for name, t in rows:
        print(f"{name:14}{t:8.2f} ms")
    print(f"{'answer':14}{ANSWER_MS:8} ms  made-up")
