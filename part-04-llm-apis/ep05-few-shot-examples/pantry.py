"""Pantry Chat, episode 5: examples in the prompt (few-shot).

Runs against the local stub (stub.py), never a paid API: run.sh sets
ANTHROPIC_BASE_URL to http://127.0.0.1:8805 and a placeholder key.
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
ASK = ("Say the intent (restock, price, add"
       " or other) and the item.")

MSGS = ["we're out of rice",
        "how much were the eggs?",
        "add 2 milk please"]


def send(message, examples=""):
    text = (PANTRY + "\n\n" + ASK + examples
            + "\n\nMessage: " + message)
    msg = {"role": "user", "content": text}
    return client.messages.create(model=MODEL,
        max_tokens=50, messages=[msg])


def route(message, examples=""):
    return send(message, examples).content[0].text


EXAMPLES = """
<examples>
<example>
Message: no eggs left
Label: restock | eggs
</example>
<example>
Message: what did the milk cost?
Label: price | milk
</example>
<example>
Message: put flour on the list
Label: add | flour
</example>
<example>
Message: thanks a lot!
Label: other | none
</example>
</examples>"""

# a trap: examples from a different job (film reviews)
FILMS = """
<examples>
<example>
Message: loved every minute
Label: positive
</example>
<example>
Message: too long and dull
Label: negative
</example>
</examples>"""

# a trap: every example has the same intent
SAME = """
<examples>
<example>
Message: no eggs left
Label: restock | eggs
</example>
<example>
Message: rice is all gone
Label: restock | rice
</example>
<example>
Message: we need milk
Label: restock | milk
</example>
</examples>"""

INTENTS = {"restock", "price", "add", "other"}


def parse(reply):
    intent, item = reply.split(" | ")
    if intent not in INTENTS:
        raise ValueError(f"bad intent: {intent!r}")
    return intent, item
