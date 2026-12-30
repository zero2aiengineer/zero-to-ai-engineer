"""Chunking (RAG #6, #11). Each public, current page is cut into sentences, then
size sentences per chunk, overlapping by one sentence when size is 2 (RAG #6: overlap),
so an error code and its fix stay together. With title=True each chunk starts with its page
title, so a sentence such as "They are valid for 24 months" still says what "they" are
(contextual retrieval, RAG #11)."""
import re
from .pages import public_pages


def sentences(text):
    return [s for s in re.split(r"(?<=[.!?])\s+", text) if s]


def chunks(pages=None, title=True, size=2):
    pages = public_pages() if pages is None else pages
    out = []
    for p in pages:
        s = sentences(p["text"])
        groups = [s[i:i + size] for i in range(max(1, len(s) - size + 1))]
        for n, g in enumerate(groups, 1):
            body = " ".join(g)
            out.append({"id": f"{p['id']}#{n}", "page": p["id"], "sents": g, "sentence": body,
                        "text": f"{p['title']}: {body}" if title else body})
    return out
