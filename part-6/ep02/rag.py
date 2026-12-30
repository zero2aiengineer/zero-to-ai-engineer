"""Bookshop Helper RAG in one file: index, retrieve, augment, generate.

Retrieval is plain word overlap (later episodes: BM25, embeddings).
generate() calls the Messages API through the official SDK; here it
points at a local stub (stub.py) that returns hand-written example
replies. No real model is called.
"""
import os, re
from pathlib import Path

import anthropic

STOP = {"a", "an", "the", "i", "my", "do", "does", "to", "of",
        "is", "can", "how", "what", "and", "in", "for", "it"}


def words(text):
    return set(re.findall(r"[a-z0-9-]+", text.lower())) - STOP


def load_pages(folder="help"):
    pages = {}
    for f in sorted(Path(folder).glob("*.md")):
        _, head, body = f.read_text().split("---\n", 2)
        meta = dict(l.split(": ", 1) for l in head.splitlines())
        pages[meta["id"]] = {**meta, "text": body.strip()}
    return pages


# 1. index: each page becomes a set of its words
def build_index(pages):
    index = {}
    for i, p in pages.items():
        text = p["title"] + " " + p["text"]
        index[i] = words(text)
    return index


# 2. retrieve: score = how many query words the page shares
def retrieve(q, index, k=2):
    score = {i: len(words(q) & w)
             for i, w in index.items()}
    return sorted(score.items(),
                  key=lambda x: -x[1])[:k]


# 3. augment: paste the top pages and the question into one prompt
def augment(q, ids, pages):
    lines = ["Answer only from these pages."]
    for i in ids:
        lines.append(f"[{i}] {pages[i]['text']}")
    lines.append(f"Question: {q}")
    return "\n".join(lines)


# 4. generate: the model writes the answer (a local stub here)
client = anthropic.Anthropic()  # key from env
MODEL = os.environ["MODEL"]


def generate(prompt):
    msgs = [{"role": "user", "content": prompt}]
    r = client.messages.create(
        model=MODEL, max_tokens=200,
        messages=msgs)
    return r.content[0].text


def ask(q, index, pages, k=2):
    ids = [i for i, s in retrieve(q, index, k)]
    print("pages:", ids)
    answer = generate(augment(q, ids, pages))
    print("answer:", answer)
