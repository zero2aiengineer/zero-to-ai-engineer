import re, pathlib
from rank_bm25 import BM25Okapi

def tokens(text):
    return re.findall(r"\w+(?:-\w+)*", text.lower())

files = sorted(pathlib.Path("help").glob("*.md"))
ids = [f.stem for f in files]
docs = [tokens(f.read_text().split("---")[2])
        for f in files]
bm25 = BM25Okapi(docs)

def search(q, k=3):
    s = bm25.get_scores(tokens(q))
    for j in s.argsort()[::-1][:k]:
        print(ids[j], round(s[j], 2))

def score(word, page):
    s = bm25.get_scores([word])
    return round(float(s[ids.index(page)]), 2)
