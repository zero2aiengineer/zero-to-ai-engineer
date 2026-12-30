"""Pantry Chat, episode 18: images and PDFs as input.

Runs against the local stub (stub.py), never a paid API: run.sh sets
ANTHROPIC_BASE_URL to http://127.0.0.1:18861 and a placeholder key.
MODEL: pick a current model ID from the provider's models page.
Keys live in environment variables, never in code.
"""
import os, math, base64, json
import anthropic

MODEL = os.environ["MODEL"]   # your model ID
client = anthropic.Anthropic()  # key from env
Q = "What is the total, in USD?"


def b64(path):
    with open(path, "rb") as f:
        raw = f.read()
    return base64.b64encode(raw).decode()


def image_block(path):
    src = {"type": "base64",
           "media_type": "image/png",
           "data": b64(path)}
    return {"type": "image", "source": src}


def pdf_block(path):
    src = {"type": "base64",
           "media_type": "application/pdf",
           "data": b64(path)}
    return {"type": "document", "source": src}


def url_block(kind, url):
    src = {"type": "url", "url": url}
    return {"type": kind, "source": src}


def message(block, question):
    text = {"type": "text", "text": question}
    return {"role": "user",
            "content": [block, text]}   # file first, then text


def ask(block, question):
    msg = message(block, question)
    r = client.messages.create(model=MODEL,
        max_tokens=300, messages=[msg])
    return r.content[0].text


def count(block, question):
    msg = message(block, question)
    r = client.messages.count_tokens(
        model=MODEL, messages=[msg])
    return r.input_tokens


def img_tokens(w, h):
    return math.ceil(w / 28) * math.ceil(h / 28)
