"""Ask your notes: parse, chunk by headings, index (BM25 + embeddings),
hybrid search with RRF, filter, top k. All retrieval runs for real."""
import re
from pathlib import Path
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer

NOTES = Path(__file__).parent / "notes"


def parse(path):
    text = path.read_text()
    _, front, body = text.split("---", 2)
    lines = front.strip().splitlines()
    meta = dict(l.split(": ", 1) for l in lines)
    meta["id"] = path.stem
    return meta, body.strip()


def slug(heading):
    return re.sub(r"[^a-z0-9]+", "-", heading.lower()).strip("-")


def chunk(meta, body):
    out, title = [], meta["title"]
    for part in re.split(r"\n(?=## )", body):
        head, _, text = part.strip().partition("\n")
        head = head.removeprefix("## ")
        out.append({
            "id": meta["id"] + "#" + slug(head),
            "status": meta.get("status", "final"),
            "text": f"{title}. {head}. {text}"})
    return out


notes = [parse(p) for p in sorted(NOTES.glob("*.md"))]
chunks = [c for m, b in notes for c in chunk(m, b)]
ids = [c["id"] for c in chunks]
texts = [c["text"] for c in chunks]


def tok(text):
    return re.findall(r"\w+(?:-\w+)*", text.lower())


bm25 = BM25Okapi([tok(t) for t in texts])
model = SentenceTransformer("all-MiniLM-L6-v2")
vecs = model.encode(texts,
                    normalize_embeddings=True)


def ranked(scores):
    order = sorted(range(len(ids)), key=lambda i: -scores[i])
    return [ids[i] for i in order]


def keyword(q):
    return ranked(bm25.get_scores(tok(q)))


def meaning(q):
    qv = model.encode(q, normalize_embeddings=True)
    return ranked(vecs @ qv)


def rrf(*rankings, k=60):
    score = {}
    for ranking in rankings:
        for r, cid in enumerate(ranking, 1):
            old = score.get(cid, 0)
            score[cid] = old + 1 / (k + r)
    return sorted(score, key=score.get,
                  reverse=True)


BY_ID = {c["id"]: c for c in chunks}


def allowed(cid):
    return BY_ID[cid]["status"] != "draft"


def hybrid(q):
    return rrf(keyword(q), meaning(q))


def search(q, k=3, how=hybrid, keep=allowed):
    return [c for c in how(q) if keep(c)][:k]


def everything(cid):
    return True


def grep(words):
    """Plain text search, like Ctrl+F."""
    return [c for c in ids if words in BY_ID[c]["text"].lower()]


def ranks_of(q, cid):
    """Where one chunk lands: keyword, meaning, hybrid."""
    return tuple([c for c in how(q) if allowed(c)].index(cid) + 1
                 for how in (keyword, meaning, hybrid))


def show(hits):
    for c in hits:
        print(c)
