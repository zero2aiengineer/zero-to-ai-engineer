"""Before: the prompt is buried inside the code (the hook scene).
A teammate changed one line of it; nothing reviewed or tested it."""
import os, anthropic

MODEL = os.environ["MODEL"]   # pick a current model ID
client = anthropic.Anthropic()  # key from env
PANTRY = "eggs 12 USD 3.20\nmilk 2 USD 1.10\nrice 1 USD 4.50"


def ask(q):
    prompt = f"""Pantry: {PANTRY}
Reply in one friendly sentence.
Question: {q}"""
    msg = {"role": "user", "content": prompt}
    r = client.messages.create(model=MODEL, max_tokens=300,
                               messages=[msg])
    return r.content[0].text
