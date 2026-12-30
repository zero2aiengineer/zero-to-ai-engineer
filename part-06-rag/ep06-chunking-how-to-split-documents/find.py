"""Bookshop Helper search for RAG #6: embed help pages and chunks with
sentence-transformers/all-MiniLM-L6-v2 and rank them by cosine similarity."""
from pathlib import Path
from sentence_transformers import SentenceTransformer

HERE = Path(__file__).parent
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")


def load(f):
    _, head, body = f.read_text().split("---", 2)
    meta = dict(line.split(": ", 1) for line in head.strip().splitlines())
    meta["text"] = body.strip()
    return meta


# The 18 current, public help pages (no archived page, no staff page).
pages = {}
for f in sorted((HERE / "help").glob("*.md")):
    p = load(f)
    if p.get("status") != "archived" and p["audience"] == "public":
        pages[p["id"]] = p["title"] + "\n" + p["text"]
terms = load(HERE / "terms-of-sale.md")["text"]   # the long page, ~1,000 words

_page_vecs = model.encode(list(pages.values()), normalize_embeddings=True)
LAST = {}  # id -> text of the last index searched (used by bot.ask)


def tokens(text):
    """How many word pieces this model's tokenizer makes (incl. 2 specials)."""
    return len(model.tokenizer(text)["input_ids"])


def search(question, chunks, k=2):
    """Rank the help pages plus the chunks of the terms page ('terms#i')."""
    ids = list(pages) + [f"terms#{i}" for i in range(len(chunks))]
    texts = list(pages.values()) + list(chunks)
    LAST.clear()
    LAST.update(zip(ids, texts))
    vecs = model.encode(list(chunks), normalize_embeddings=True)
    q = model.encode(question, normalize_embeddings=True)
    scores = list(_page_vecs @ q) + list(vecs @ q)   # cosine (unit vectors)
    top = sorted(zip(ids, scores), key=lambda p: -p[1])[:k]
    return [(i, round(float(s), 3)) for i, s in top]
