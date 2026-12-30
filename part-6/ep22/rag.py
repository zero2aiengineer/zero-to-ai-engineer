"""Grounded prompt with chunk-id citations; the answer step goes to the
local stub (stub.py), which returns hand-written example replies."""
import os
import re
import anthropic
from notes import BY_ID, search

MODEL = os.environ["MODEL"]  # pick a current model ID from the models page
client = anthropic.Anthropic()  # key from ANTHROPIC_API_KEY; here a stub

RULES = """Answer only from the notes below.
Cite the chunk id in [ ] after each sentence.
If the notes do not say, reply: I don't know."""


def prompt(q, hits):
    notes = "\n".join(
        f'<note id="{c}">{BY_ID[c]["text"]}</note>'
        for c in hits)
    return f"{RULES}\n\n{notes}\n\nQuestion: {q}"


def generate(p):
    r = client.messages.create(
        model=MODEL, max_tokens=300,
        messages=[{"role": "user", "content": p}])
    return r.content[0].text


def cites(answer):
    return re.findall(r"\[([\w#-]+)\]", answer)


def ask(q, k=3):
    hits = search(q, k)
    reply = generate(prompt(q, hits))
    bad = [c for c in cites(reply) if c not in hits]
    return reply, bad


def peek(text, w=48):
    for line in text.splitlines():
        print(line if len(line) <= w else line[:w - 3] + "...")
