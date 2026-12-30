import re, pathlib
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer
def tokens(text):
    return re.findall(r"\w+(?:-\w+)*", text.lower())
files = sorted(pathlib.Path("help").glob("*.md"))
ids = [f.stem for f in files]
texts = [f.read_text().split("---")[2] for f in files]
bm25 = BM25Okapi([tokens(t) for t in texts])
model = SentenceTransformer("all-MiniLM-L6-v2")
E = model.encode(texts)
spain = "How long does delivery to Spain take?"
# ---- the 15 lines on screen ----
def ranked(s):
    return [ids[j] for j in s.argsort()[::-1]]
def keyword(q):
    return ranked(bm25.get_scores(tokens(q)))
def meaning(q):
    s = model.similarity(model.encode(q), E)[0]
    return ranked(s.numpy())
def rrf(*rankings, k=60):
    score = {}
    for ranking in rankings:
        for r, doc in enumerate(ranking, 1):
            old = score.get(doc, 0)
            score[doc] = old + 1 / (k + r)
    return sorted(score, key=score.get,
                  reverse=True)
# ---- end ----
print(rrf(keyword(spain), meaning(spain))[:3])
