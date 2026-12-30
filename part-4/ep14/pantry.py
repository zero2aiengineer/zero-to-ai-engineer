"""Pantry Chat, episode 14: long context.

Runs against the local stub (stub.py), never a paid API: run.sh sets
ANTHROPIC_BASE_URL to http://127.0.0.1:18714 and a placeholder key.
MODEL: pick a current model ID from the provider's models page.
Keys live in environment variables, never in code.
"""
import os, anthropic

MODEL = os.environ["MODEL"]   # your model ID
client = anthropic.Anthropic()  # key from env

FILL = ["eggs 12 USD 3.20", "milk 2 USD 1.10",
        "bread 1 USD 2.40", "tea 1 USD 2.80"]
RICE = "rice 1 USD 4.50"
# a year of receipts, one a day; rice only on day 183
RECEIPTS = [f"Day {d}: " + (RICE if d == 183 else FILL[d % 4])
            for d in range(1, 366)]
Q = "When did I buy rice?"


def tokens(prompt):
    msg = {"role": "user", "content": prompt}
    r = client.messages.count_tokens(
        model=MODEL, messages=[msg])
    return r.input_tokens


def ask(prompt):
    msg = {"role": "user", "content": prompt}
    r = client.messages.create(
        model=MODEL, max_tokens=300, messages=[msg])
    return r.content[0].text


def wrap(i, text):
    return (f'<document index="{i}">\n'
            f"<source>receipt {i}</source>\n"
            f"<document_content>\n{text}\n"
            "</document_content>\n</document>")


def build(docs, question):
    body = "\n".join(wrap(i, d) for i, d
                     in enumerate(docs, 1))
    return (f"<documents>\n{body}\n</documents>\n\n"
            "Quote the lines that answer this in "
            "<quotes> tags, then answer.\n"
            f"Question: {question}")


def needle_test(pos):
    d = [r for r in RECEIPTS if RICE not in r]
    d.insert(pos, "Day 183: " + RICE)
    return "183" in ask(build(d, Q))
