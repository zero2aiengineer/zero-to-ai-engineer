"""Baseline: keyword search (BM25, as in RAG #3) over public pages, no model.
Reply = the sentence of the top page that shares most words with the question, plus its page id.
Hand off when the top BM25 score is below THRESHOLD (picked by hand; a knob, not a law)."""
import re
from rank_bm25 import BM25Okapi
from .pages import public_pages
HANDOFF = "I can't answer that from our help pages. I'll pass you to a person."
THRESHOLD = 2.0
STOP = set("a an the is are am do does did i my me you your we our can of to for on in it "
           "what when how how long many much who where will be with after at and or if this".split())

def words(s):
    return [w for w in re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", s.lower()) if w not in STOP]

PAGES = public_pages()
INDEX = BM25Okapi([words(p["title"] + " " + p["text"]) for p in PAGES])

def ask(question):
    q = words(question)
    scores = INDEX.get_scores(q)
    best = max(range(len(PAGES)), key=lambda i: scores[i])
    if scores[best] < THRESHOLD:
        return {"reply": HANDOFF, "cite": None, "score": round(float(scores[best]), 2)}
    page = PAGES[best]
    sents = re.split(r"(?<=[.!?])\s+", page["text"])
    top = max(sents, key=lambda s: len(set(q) & set(words(s))))
    return {"reply": f"{top} [{page['id']}]", "cite": page["id"], "score": round(float(scores[best]), 2)}
