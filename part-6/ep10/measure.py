"""Hit@1 and recall@3 on the 8 chatty turns: the last message as-is
versus its standalone rewrite (example rewrites from the stub)."""
from helpcentre import search, bm25_search
from rewrite import rewrite
from chats import CHATS

rows = [(gold, chat[-1][1], rewrite(chat)) for gold, chat in CHATS]
for name, fn in [("embeddings", search), ("bm25", bm25_search)]:
    for label, col in [("as typed", 1), ("rewritten", 2)]:
        hits = [[p for p, _ in fn(r[col])] for r in rows]
        h1 = sum(r[0] == h[0] for r, h in zip(rows, hits))
        r3 = sum(r[0] in h for r, h in zip(rows, hits))
        print(f"{name:10} {label:9}  hit@1 {h1}/8  recall@3 {r3}/8")
