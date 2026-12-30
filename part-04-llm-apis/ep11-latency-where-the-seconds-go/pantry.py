"""Pantry Chat, episode 11: latency.

Runs against the local stub (stub.py), never a paid API: run.sh sets
ANTHROPIC_BASE_URL to http://127.0.0.1:18437 and a placeholder key.
MODEL: pick a current model ID from the provider's models page.
Keys live in environment variables, never in code.
"""
import os, time, anthropic
from collections import namedtuple

MODEL = os.environ["MODEL"]     # your model ID
client = anthropic.Anthropic()  # key from env
PANTRY = """Pantry:
eggs 12 USD 3.20
milk 2 USD 1.10
rice 1 USD 4.50"""

Timing = namedtuple("Timing", "ttft gen total out")


def req(prompt, max_tokens=500):
    text = PANTRY + "\n\n" + prompt
    return dict(model=MODEL, max_tokens=max_tokens,
                messages=[{"role": "user", "content": text}])


def send(prompt, max_tokens=500):
    return client.messages.create(**req(prompt, max_tokens))


def ask(prompt, max_tokens=500):
    return send(prompt, max_tokens).content[0].text


def timed(prompt):
    """Stream one reply; time the first and last text."""
    first = last = None
    t0 = time.perf_counter()
    with client.messages.stream(**req(prompt)) as s:
        for text in s.text_stream:
            last = time.perf_counter()
            if first is None: first = last
        msg = s.get_final_message()
    end = time.perf_counter()
    out = msg.usage.output_tokens
    return Timing(first - t0, last - first,
                  end - t0, out)
