"""Pantry Chat, episode 12: prompt caching.

Runs against the local stub (stub_server.py), never a paid API: run.sh sets
ANTHROPIC_BASE_URL to http://127.0.0.1:18612 and a placeholder key.
MODEL: pick a current model ID from the provider's models page.
Keys live in environment variables, never in code.
"""
import os, time, anthropic

MODEL = os.environ["MODEL"]      # your model ID
client = anthropic.Anthropic()   # key from env
GUIDE = open("guide.txt").read()  # 2,000 stub tokens, never changes
SHORT = "Pantry: eggs 12, milk 2, rice 1."


def send(system_text, q, cache=True):
    block = {"type": "text", "text": system_text}
    if cache:
        block["cache_control"] = {"type": "ephemeral"}
    return client.messages.create(
        model=MODEL, max_tokens=300, system=[block],
        messages=[{"role": "user", "content": q}])


def ask(q, cache=True):
    return send(GUIDE, q, cache)


def ask_now(q):  # NOT this: a changing line before the guide
    return send(f"Now: {time.time_ns()}\n" + GUIDE, q)


def ask_short(q):  # a prefix under the minimum
    return send(SHORT, q)


def show(r):
    u = r.usage
    print("write", u.cache_creation_input_tokens,
          " read", u.cache_read_input_tokens,
          " new", u.input_tokens)
