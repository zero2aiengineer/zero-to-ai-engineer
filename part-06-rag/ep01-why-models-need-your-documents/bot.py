"""Bookshop Helper's answer step. The client talks to whatever
ANTHROPIC_BASE_URL says: in this course, a local stub (stub.py)
that returns hand-written example replies. Keys live in
environment variables, never in code."""
import os
import anthropic

MODEL = os.environ["MODEL"]  # pick a current model ID from the models page
client = anthropic.Anthropic()


def build(question, docs=()):
    """The prompt: the question, plus any help pages we pass in."""
    if not docs:
        return question
    text = "\n\n".join(d["title"] + "\n" + d["text"] for d in docs)
    return f"Answer using these help pages:\n\n{text}\n\nQuestion: {question}"


def ask(question, docs=()):
    r = client.messages.create(
        model=MODEL, max_tokens=200,
        messages=[{"role": "user", "content": build(question, docs)}])
    return r.content[0].text
