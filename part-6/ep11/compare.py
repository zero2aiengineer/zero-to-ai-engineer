"""Rank of the right chunk for each test question: plain chunks vs
chunks with their (example) context prepended, BM25 and embeddings."""
import json
from find import terms, parts, bm25, embed, rank_of
from context import contextualise

ctxd = contextualise(terms, parts)
tests = json.load(open("questions.json"))
print("question | gold | bm25 plain -> ctx | embed plain -> ctx")
for q, g in tests:
    r = [rank_of(g, f(q, c, k=17)) for f in (bm25, embed) for c in (parts, ctxd)]
    print(f"{q} | terms#{g} | {r[0]} -> {r[1]} | {r[2]} -> {r[3]}")
