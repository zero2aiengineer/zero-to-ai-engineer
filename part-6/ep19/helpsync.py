"""Keep Bookshop Helper's Chroma index in step with its help folder.

Embeddings: all-MiniLM-L6-v2 (sentence-transformers). Vector DB: Chroma,
in memory. Answer step: a local stub (example replies only).
"""
import os, shutil
import hashlib
from pathlib import Path
import chromadb
from sentence_transformers import SentenceTransformer
import anthropic

MODEL = os.environ["MODEL"]       # pick a current model ID from the provider's models page
client = anthropic.Anthropic()    # key from ANTHROPIC_API_KEY; here a local stub


def load(folder="site"):
    pages = {}
    for f in sorted(Path(folder).glob("*.md")):
        _, front, body = f.read_text().split("---", 2)
        p = dict(line.split(": ", 1) for line in front.strip().splitlines())
        p["text"] = p["title"] + ". " + body.strip()
        pages[p["id"]] = p
    return pages


def fingerprint(text):
    return hashlib.sha256(
        text.encode()).hexdigest()


model = SentenceTransformer("all-MiniLM-L6-v2")


def embed(texts):
    return model.encode(texts, normalize_embeddings=True).tolist()


db = chromadb.Client()
col = db.create_collection("help", configuration={"hnsw": {"space": "cosine"}})


def meta(p, version):
    return {"hash": fingerprint(p["text"]),
            "updated": p["updated"],
            "version": version}


def first_build(folder="site"):
    pages = load(folder)
    ids = list(pages)
    texts = [pages[i]["text"] for i in ids]
    col.add(ids=ids, embeddings=embed(texts), documents=texts,
            metadatas=[meta(pages[i], 1) for i in ids])


def stored():
    got = col.get(include=["metadatas"])
    return dict(zip(got["ids"], got["metadatas"]))


def plan(pages, old):
    new = [i for i in pages if i not in old]
    changed = [i for i in pages if i in old and
               fingerprint(pages[i]["text"])
               != old[i]["hash"]]
    removed = [i for i in old if i not in pages]
    return new, changed, removed


def sync(folder="site"):
    pages, old = load(folder), stored()
    new, changed, removed = plan(pages, old)
    for i in new + changed:
        p = pages[i]
        v = old[i]["version"] + 1 if i in old else 1
        col.upsert(ids=[i],
                   embeddings=embed([p["text"]]),
                   documents=[p["text"]],
                   metadatas=[meta(p, v)])
    if removed:
        col.delete(ids=removed)
    print(f"new {len(new)}, changed {len(changed)},"
          f" removed {len(removed)}")


# Why one upsert() per page: with chromadb 1.5.9 in memory, a single upsert()
# call holding both a new id and an existing id sometimes left one record out
# of query() results (stress.py: 11 and 8 misses in 30 trials each), although get() found
# it. One id per call (this code) gave 0 misses in 30 trials. See the episode notes.


def search(q, k=2):
    res = col.query(query_embeddings=embed([q]), n_results=k)
    return res["ids"][0], [round(d, 3) for d in res["distances"][0]]


def augment(q, ids):
    got = col.get(ids=ids)
    by = dict(zip(got["ids"], got["documents"]))
    pages_txt = "\n".join(f"[{i}] {by[i]}" for i in ids)
    return "Answer only from these help pages.\n" + pages_txt + "\nQuestion: " + q


def generate(prompt):
    msg = client.messages.create(model=MODEL, max_tokens=200,
                                 messages=[{"role": "user", "content": prompt}])
    return msg.content[0].text


def ask(q, k=2):
    ids, _ = search(q, k)
    print("pages:", ids)
    print("answer:", generate(augment(q, ids)))


def edit_site(folder="site"):
    """Simulate the help team's edits on 1 Dec 2026 (made-up)."""
    f = Path(folder)
    (f / "contact.md").write_text(
        "---\nid: contact\ntitle: Contacting us\nupdated: 2026-12-01\naudience: public\n---\n"
        "Our support team answers chat messages 8 am to 8 pm, seven days a week (UK time). "
        "Email replies take up to 2 working days.\n")
    (f / "returns-books-2025.md").unlink()
    (f / "gift-wrap.md").write_text(
        "---\nid: gift-wrap\ntitle: Gift wrapping\nupdated: 2026-12-01\naudience: public\n---\n"
        "Add gift wrapping at checkout for GBP 2.50 per book. We add a printed message card for free.\n")


def fresh_site(folder="site", src="help"):
    shutil.rmtree(folder, ignore_errors=True)
    shutil.copytree(src, folder)
