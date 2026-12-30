"""Pantry Chat, episode 13: batch processing.

Runs against the local stub (stub.py), never a paid API: run.sh sets
ANTHROPIC_BASE_URL to http://127.0.0.1:18913 and a placeholder key.
MODEL: pick a current model ID from the provider's models page.
Keys live in environment variables, never in code.
"""
import os, time, anthropic

MODEL = os.environ["MODEL"]     # your model ID
client = anthropic.Anthropic()  # key from env
batches = client.messages.batches
PANTRY = "Pantry: eggs 12 USD 3.20, milk 2 USD 1.10, rice 1 USD 4.50"
QS = ["How many eggs?", "Is there milk?", "What costs most?"]


def req(i, q):
    return {"custom_id": f"q-{i}",
        "params": dict(model=MODEL,
            max_tokens=100, system=PANTRY,
            messages=[{"role": "user",
                       "content": q}])}


def wait_for(bid, every=60):
    while True:
        b = batches.retrieve(bid)
        if b.processing_status == "ended":
            return b
        time.sleep(every)
