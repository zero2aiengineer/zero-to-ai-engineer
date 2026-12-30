"""Bookshop Helper's answer step. The client talks to whatever
ANTHROPIC_BASE_URL says: in this course, a local stub (stub.py)
that returns hand-written example replies. Keys live in
environment variables, never in code."""
import os
import anthropic
import find

MODEL = os.environ["MODEL"]  # pick a current model ID from the models page
client = anthropic.Anthropic()


def build(question, hits):
    text = "\n\n".join(find.LAST[i] for i, _ in hits)
    return f"Answer using these help pages:\n\n{text}\n\nQuestion: {question}"


def ask(question, hits):
    r = client.messages.create(
        model=MODEL, max_tokens=200,
        messages=[{"role": "user", "content": build(question, hits)}])
    return r.content[0].text
