"""Pantry Chat, episode 4: prompt clarity.

Runs against the local stub (stub.py), never a paid API: run.sh sets
ANTHROPIC_BASE_URL to http://127.0.0.1:8799 and a placeholder key.
MODEL: pick a current model ID from the provider's models page.
Keys live in environment variables, never in code.
"""
import os, anthropic

MODEL = os.environ["MODEL"]   # your model ID
client = anthropic.Anthropic()  # key from env
# PANTRY holds the three pantry lines
PANTRY = """Pantry:
eggs 12 USD 3.20
milk 2 USD 1.10
rice 1 USD 4.50"""


def send(prompt, max_tokens=300):
    text = PANTRY + "\n\n" + prompt
    msg = {"role": "user", "content": text}
    return client.messages.create(
        model=MODEL, max_tokens=max_tokens,
        messages=[msg])


def ask(prompt, max_tokens=300):
    return send(prompt, max_tokens).content[0].text


PROMPT = """Task: add up what the pantry cost.
Context: each price is for the whole line.
The total goes into a budget app.
Reader: a program, not a person.
Format: only the number, like 8.80.
Length: one line, nothing else.
If unsure: reply exactly NOT IN LIST."""


def check(reply):
    try:
        float(reply)
        return True
    except ValueError:
        return reply == "NOT IN LIST"
