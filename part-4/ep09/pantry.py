"""Pantry Chat, episode 9: streaming responses.

Runs against the local stub (stub.py), never a paid API: run.sh sets
ANTHROPIC_BASE_URL to http://127.0.0.1:18937 and a placeholder key.
MODEL: pick a current model ID from the provider's models page.
Keys live in environment variables, never in code.
"""
import os, json, time, anthropic

MODEL = os.environ["MODEL"]   # your model ID
client = anthropic.Anthropic()  # key from env
PANTRY = """Pantry:
eggs 12 USD 3.20
milk 2 USD 1.10
rice 1 USD 4.50"""


def msgs(q):
    return [{"role": "user", "content": PANTRY + "\n\n" + q}]


def ask(q, max_tokens=300):
    r = client.messages.create(
        model=MODEL, max_tokens=max_tokens, messages=msgs(q))
    return r.content[0].text


def ask_live(q):
    with client.messages.stream(
        model=MODEL, max_tokens=300,
        messages=msgs(q),
    ) as s:
        for text in s.text_stream:
            print(text, end="", flush=True)
        return s.get_final_message()


def events(raw):
    for block in raw.strip().split("\n\n"):
        for line in block.splitlines():
            if line.startswith("data: "):
                yield json.loads(line[6:])


def timings(q):
    """Seconds to the first text piece, and to the end."""
    t = time.perf_counter()
    first = None
    with client.messages.stream(model=MODEL, max_tokens=300,
                                messages=msgs(q)) as s:
        for text in s.text_stream:
            if first is None:
                first = time.perf_counter() - t
    return round(first, 1), round(time.perf_counter() - t, 1)
