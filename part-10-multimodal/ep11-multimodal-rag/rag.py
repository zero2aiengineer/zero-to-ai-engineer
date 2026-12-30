"""Bookshop Helper's multimodal RAG lab (See and Hear #11). All data made up.

Text pages: the shared help centre (public, not archived). Image pages: three PNGs drawn by
make_kb.py. Embeddings: all-MiniLM-L6-v2 from the local Hugging Face cache (no download).
"""
import json, math, os, pathlib
os.environ.setdefault("HF_HUB_OFFLINE", "1")
import numpy as np
from sentence_transformers import SentenceTransformer

HERE = pathlib.Path(__file__).parent
HELP = pathlib.Path(os.environ.get("SHARED", HERE.parent / "shared")) / "help"
IMAGES = ["delivery_zones.png", "returns_flow.png", "size_table.png"]
QS = json.loads((HERE / "questions.json").read_text())
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", device="cpu")


def text_pages():
    pages = []
    for p in sorted(HELP.glob("*.md")):
        head, body = p.read_text().split("---", 2)[1:]
        meta = dict(l.split(": ", 1) for l in head.strip().splitlines())
        if meta.get("status") == "archived" or meta.get("audience") == "staff":
            continue
        pages.append({"source": meta["id"], "text": meta["title"] + ". " + body.strip()})
    return pages


def ocr_pages(engine="vision"):
    ocr = json.loads((HERE / "ocr.json").read_text())
    return [{"source": f, "text": " ".join(ocr[f][engine]), "image": f} for f in IMAGES]


class Index:
    def __init__(self, docs):
        self.docs = docs
        self.vecs = model.encode([d["text"] for d in docs], normalize_embeddings=True)

    def search(self, q, k=3):
        v = model.encode([q], normalize_embeddings=True)[0]
        s = self.vecs @ v
        top = np.argsort(-s)[:k]
        return [(self.docs[i]["source"], round(float(s[i]), 3)) for i in top]


def recall(index, k=3, qs=QS):
    hits = [q["gold"] in [s for s, _ in index.search(q["q"], k)] for q in qs]
    return sum(hits), len(hits)


def split(qs=QS):
    img = [q for q in qs if q["gold"].endswith(".png")]
    return [q for q in qs if q not in img], img


def image_tokens(w, h):
    """Claude vision docs, at the time of writing: ceil(w/28) x ceil(h/28) visual tokens."""
    return math.ceil(w / 28) * math.ceil(h / 28)


IN_PRICE = 1.80   # made-up USD per million input tokens (check the provider's pricing page)
OUT_PRICE = 9.00  # made-up USD per million output tokens
