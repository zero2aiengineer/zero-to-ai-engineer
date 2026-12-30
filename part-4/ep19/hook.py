import os, anthropic
client = anthropic.Anthropic()
MODEL = os.environ["MODEL"]


def ask(q):  # no history: one message each
    msg = {"role": "user", "content": q}
    r = client.messages.create(
        model=MODEL, max_tokens=300,
        messages=[msg])
    return r.content[0].text
