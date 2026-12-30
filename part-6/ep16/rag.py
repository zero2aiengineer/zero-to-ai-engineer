"""Bookshop Helper's pipeline: retrieve, consolidate, generate.
Retrieval is real; the answer step goes to the local stub (stub.py)."""
import os
import re
import anthropic
from helpcentre import PAGES, ids, bm25, embed, rank_of

MODEL = os.environ["MODEL"]  # pick a current model ID from the models page
client = anthropic.Anthropic()


def words(page):
    return len(PAGES[page].split())


def fit(hits, budget=64):
    """Consolidate: keep pages in rank order until the word budget is full."""
    kept, used = [], 0
    for page, _ in hits:
        if used + words(page) > budget:
            break
        kept.append(page)
        used += words(page)
    return kept


def ask(question, pages):
    text = "\n\n".join(PAGES[p] for p in pages)
    prompt = f"Answer using these help pages:\n\n{text}\n\nQuestion: {question}"
    r = client.messages.create(
        model=MODEL, max_tokens=300,
        messages=[{"role": "user", "content": prompt}])
    return r.content[0].text


def answer(question):
    """The whole bot: embeddings top 3, fit to budget, then ask."""
    return ask(question, fit(embed(question, k=3)))


def show(hits):
    for page, score in hits:
        print(page, score)


def is_table(reply):
    """A Markdown table has lines that start and end with |."""
    rows = [l for l in reply.splitlines() if l.strip().startswith("|")]
    return len(rows) >= 2


def prices(text):
    return re.findall(r"GBP \d+(?:\.\d\d)?", text)
