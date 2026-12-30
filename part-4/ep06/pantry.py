"""Pantry Chat, episode 6: asking the model to think step by step.

Runs against the local stub (stub.py), never a paid API: run.sh sets
ANTHROPIC_BASE_URL to http://127.0.0.1:18606 and a placeholder key.
MODEL: pick a current model ID from the provider's models page.
Keys live in environment variables, never in code.
"""
import os, re, anthropic

MODEL = os.environ["MODEL"]   # your model ID
client = anthropic.Anthropic()  # key from env
PANTRY = """Pantry:
eggs 12 USD 3.20
milk 2 USD 1.10
rice 1 USD 4.50
Each price is for the whole line.
Eggs come in boxes of 12, milk in packs of 2."""

Q = "I need 30 eggs. What do the extra boxes cost?"

EX = """Q: I need 5 milks. Extra cost?
A: 5 - 2 = 3 more milks.
3 / 2 = 1.5, so buy 2 packs.
2 x USD 1.10 = USD 2.20."""

STEPS = """Think step by step.
Then put only the final number
in <answer></answer> tags."""


def send(prompt, max_tokens=1000, **kw):
    msg = {"role": "user", "content": PANTRY + "\n\n" + prompt}
    return client.messages.create(
        model=MODEL, max_tokens=max_tokens,
        messages=[msg], **kw)


def ask(prompt, **kw):
    r = send(prompt, **kw)
    for b in r.content:
        if b.type == "text":
            return b.text


def final(r):
    m = re.search("<answer>(.+?)</answer>", r)
    if m is None:
        raise ValueError("no answer tag")
    return float(m.group(1))
