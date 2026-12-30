"""Grounded answers with page-id citations, for RAG #12.

Retrieval (helpdesk.py) runs for real. generate() calls the Messages API
through the official anthropic SDK; here ANTHROPIC_BASE_URL points at a
local stub (stub.py) that returns hand-written example replies.
"""
import os, re
import anthropic
from helpdesk import text, search, top

MODEL = os.environ["MODEL"]      # pick a current model ID from the provider's models page
client = anthropic.Anthropic()   # key from ANTHROPIC_API_KEY; here a local stub

RULES = """Answer only from the pages below.
After each sentence, cite its page id in [ ].
If the pages do not say, reply: I don't know."""


def bare(q, ids):                # no rules: the hook's prompt
    pages = "\n".join(
        f'<page id="{i}">{text[i]}</page>'
        for i in ids)
    return f"{pages}\n\nQuestion: {q}"


def augment(q, ids):             # grounding rules + tagged pages
    return RULES + "\n\n" + bare(q, ids)


def peek(prompt, w=44):
    for line in prompt.splitlines():
        print(line if len(line) <= w else line[:w - 3] + "...")


def generate(prompt):
    r = client.messages.create(model=MODEL, max_tokens=300,
        messages=[{"role": "user", "content": prompt}])
    return r.content[0].text


def cites(answer):
    return re.findall(r"\[([a-z0-9-]+)\]", answer)


def check(answer, ids):
    found = cites(answer)
    if not found and "I don't know" not in answer:
        return ["no citation"]
    return [c for c in found if c not in ids]


def ask(q, k=2):
    ids = [i for i, s in search(q, k)]
    answer = generate(augment(q, ids))
    print("pages:", ids)
    print("answer:", answer)
    print("problems:", check(answer, ids))
