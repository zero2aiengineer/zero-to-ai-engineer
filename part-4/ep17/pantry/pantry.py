"""Pantry Chat, episode 17: prompts as code.

Runs against the local stub (stub.py), never a paid API: run.sh sets
ANTHROPIC_BASE_URL to http://127.0.0.1:18437 and a placeholder key.
MODEL: pick a current model ID from the provider's models page.
Keys live in environment variables, never in code.
"""
import os, anthropic
from prompting import render, PANTRY

MODEL = os.environ["MODEL"]   # your model ID
client = anthropic.Anthropic()  # key from env


def ask(prompt):
    msg = {"role": "user", "content": prompt}
    r = client.messages.create(model=MODEL, max_tokens=300,
                               messages=[msg])
    return r.content[0].text
