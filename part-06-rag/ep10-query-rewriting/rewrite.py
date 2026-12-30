"""Query rewriting and HyDE for Bookshop Helper.

Runs against the local stub (stub.py), never a paid API: run.sh sets
ANTHROPIC_BASE_URL to http://127.0.0.1:8799 and a placeholder key.
MODEL: pick a current model ID from the provider's models page.
Keys live in environment variables, never in code."""
import os
import anthropic

MODEL = os.environ["MODEL"]      # your model ID
client = anthropic.Anthropic()   # key from env

REWRITE = """Rewrite the customer's last message
as one standalone search query for our help
centre. Use words a help page would use.
Reply with the query only."""

# HyDE's web-search instruction (Gao et al. 2022, A.1.1)
HYDE = """Please write a passage to answer the question
Question: {q}
Passage:"""


def ask(prompt):
    msg = {"role": "user", "content": prompt}
    r = client.messages.create(model=MODEL, max_tokens=200,
                               messages=[msg])
    return r.content[0].text


def rewrite(chat):
    lines = [f"{who}: {text}" for who, text in chat]
    return ask(REWRITE + "\n\n" + "\n".join(lines))


def hyde(question):
    return ask(HYDE.format(q=question))
