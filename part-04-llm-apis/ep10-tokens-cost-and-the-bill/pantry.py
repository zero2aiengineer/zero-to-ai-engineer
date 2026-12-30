"""Pantry Chat, episode 10: tokens, cost and estimating a bill.

Runs against the local stub (stub.py), never a paid API: run.sh sets
ANTHROPIC_BASE_URL to http://127.0.0.1:18710 and a placeholder key.
MODEL: pick a current model ID from the provider's models page.
Keys live in environment variables, never in code.
PRICES ARE MADE UP for the maths. Check the provider's pricing page.
"""
import os, anthropic

MODEL = os.environ["MODEL"]     # your model ID
client = anthropic.Anthropic()  # key from env
PANTRY = """Pantry:
eggs 12 USD 3.20
milk 2 USD 1.10
rice 1 USD 4.50"""
SYSTEM = "Answer from the pantry list."

# made-up prices, USD per million tokens
IN, OUT = 1.80, 9.00


def send(question, max_tokens=300):
    msg = {"role": "user", "content": PANTRY + "\n\n" + question}
    return client.messages.create(
        model=MODEL, max_tokens=max_tokens,
        system=SYSTEM, messages=[msg])


def cost(usage):
    return (usage.input_tokens * IN
            + usage.output_tokens * OUT
            ) / 1_000_000


def monthly(per_call, per_day, days=30):
    return round(per_call * per_day * days, 2)
