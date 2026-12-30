"""Approach B: retrieve, then send the retrieved page image itself to a vision model, with sources.

The model is a local stub (stub.py) in the documented Messages shape: replies are hand-written
example replies, never a real model. MODEL and the stub's URL come from the environment.
"""
import base64, os, re
import anthropic
from PIL import Image
from rag import Index, text_pages, ocr_pages, image_tokens

MODEL = os.environ["MODEL"]          # pick a current model ID from the provider's models page
client = anthropic.Anthropic()       # key and base URL from environment variables
index = Index(text_pages() + ocr_pages())   # retrieval key: OCR text (approach A)
DOCS = {d["source"]: d for d in index.docs}


def image_block(path):
    data = base64.b64encode(open(path, "rb").read()).decode()
    return {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": data}}


def blocks(hits):
    """Image pages go in as pixels; text pages as text. Each one is labelled with its source."""
    out = []
    for src, _ in hits:
        d = DOCS[src]
        if d.get("image"):
            out += [{"type": "text", "text": f"[{src}]"}, image_block(d["image"])]
        else:
            out.append({"type": "text", "text": f"[{src}] {d['text']}"})
    return out


ASK = "Answer from the sources only. Cite each source you used in [brackets]."


def answer(q, k=2):
    hits = index.search(q, k)
    msg = client.messages.create(model=MODEL, max_tokens=300, messages=[{"role": "user",
        "content": blocks(hits) + [{"type": "text", "text": ASK + "\nQuestion: " + q}]}])
    return msg.content[0].text, [s for s, _ in hits], msg.usage


def cited(reply):
    return re.findall(r"\[([\w.-]+)\]", reply)


def check(reply, retrieved):
    c = cited(reply)
    if not c:
        return "no source cited"
    bad = [s for s in c if s not in retrieved]
    return f"cites {bad} but it was not retrieved" if bad else "ok"


def tokens(path):
    w, h = Image.open(path).size
    return (w, h), image_tokens(w, h)
