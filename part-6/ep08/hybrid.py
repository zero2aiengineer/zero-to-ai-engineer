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

def ranked(s):
    return [ids[j] for j in s.argsort()[::-1]]

def keyword_scores(q):
    return bm25.get_scores(tokens(q))

def meaning_scores(q):
    q_vec = model.encode(q)
    return model.similarity(q_vec, E)[0].numpy()

def keyword(q):
    return ranked(keyword_scores(q))

def meaning(q):
    return ranked(meaning_scores(q))

def rrf(*rankings, k=60):
    score = {}
    for ranking in rankings:
        for r, doc in enumerate(ranking, 1):
            old = score.get(doc, 0)
            score[doc] = old + 1 / (k + r)
    return sorted(score, key=score.get,
                  reverse=True)

def hybrid(q, k=60):
    return rrf(keyword(q), meaning(q), k=k)

def rank(results, page):
    return results.index(page) + 1

def show(results, n=3):
    for i, page in enumerate(results[:n], start=1):
        print(i, page)
