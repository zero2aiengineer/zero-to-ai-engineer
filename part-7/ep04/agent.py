"""The agent loop from Agents #3, run once with each tool.

Runs against the local stub (stub.py), never a paid API: run.sh sets
ANTHROPIC_BASE_URL to http://127.0.0.1:8804 and a placeholder key.
MODEL: pick a current model ID from the provider's models page.
Keys live in environment variables, never in code.
"""
import os
import anthropic
from tools import BAD, GOOD, RUN

MODEL = os.environ["MODEL"]      # your model ID
client = anthropic.Anthropic()   # key from env
Q = "Where is my order 1004?"


def agent(q, tool, max_steps=6):
    messages = [{"role": "user", "content": q}]
    sent = errors = 0
    for step in range(1, max_steps + 1):
        r = client.messages.create(model=MODEL, max_tokens=500,
                                   tools=[tool], messages=messages)
        if r.stop_reason != "tool_use":
            print(f"sent back {sent} chars, errors: {errors}")
            return r.content[-1].text
        messages.append({"role": "assistant", "content": r.content})
        res = []
        for b in r.content:
            if b.type != "tool_use":
                continue
            out, bad = RUN[b.name](b.input)
            sent, errors = sent + len(out), errors + bad
            print(f"{step}. {b.input} → "
                  f"{'error' if bad else 'ok'}, {len(out)} chars")
            res.append({"type": "tool_result", "tool_use_id": b.id,
                        "content": out, "is_error": bad})
        messages.append({"role": "user", "content": res})
    return f"Stopped after {max_steps} steps."
