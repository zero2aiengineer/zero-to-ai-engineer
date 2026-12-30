"""Bookshop Helper, episode 1: ask(), retrieval over help pages, JSON replies."""
import os, pathlib, json
os.environ["HF_HUB_OFFLINE"] = "1"
import anthropic
from sentence_transformers import SentenceTransformer
from sentence_transformers.util import cos_sim

MODEL = os.environ["MODEL"]          # pick a current model ID from the provider's models page
client = anthropic.Anthropic(base_url=os.environ["STUB_URL"])  # key from ANTHROPIC_API_KEY env var

SHARED = pathlib.Path(__file__).resolve().parents[1] / "shared"

def load_pages():
    pages = []
    for p in sorted((SHARED / "help").glob("*.md")):
        head, body = p.read_text().split("---", 2)[1:]
        meta = dict(l.split(": ", 1) for l in head.strip().splitlines())
        if meta.get("status") == "archived" or meta.get("audience") == "staff":
            continue
        pages.append({"id": meta["id"], "text": body.strip()})
    return pages

def ask(q, system=""):
    kw = {"system": system} if system else {}
    msg = client.messages.create(model=MODEL, max_tokens=200,
                                 messages=[{"role": "user", "content": q}], **kw)
    return msg.content[0].text

MINI = "sentence-transformers/all-MiniLM-L6-v2"
enc = SentenceTransformer(MINI, device="cpu")
pages = load_pages()
vecs = enc.encode([p["text"] for p in pages])

def search(q, k=1):
    qv = enc.encode([q])
    sims = cos_sim(qv, vecs)[0]
    best = sims.argsort(descending=True)[:k]
    return [(pages[i]["id"], round(float(sims[i]), 2))
            for i in best]

TEXT = {p["id"]: p["text"] for p in pages}

def ask_with_help(q):
    pid = search(q)[0][0]
    page = TEXT[pid]
    prompt = f"Help page:\n{page}\n\nQuestion: {q}"
    return ask(prompt)

SYSTEM = ('Reply only with JSON: '
          '{"label": ..., "reply": ...}. '
          'label is one of: orders, returns, '
          'delivery, stock, account, other.')
