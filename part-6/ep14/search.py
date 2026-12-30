# Two searchers over the 20 help pages, as in RAG #8: BM25 (rank_bm25) and
# embeddings (all-MiniLM-L6-v2). Each returns all 20 page ids, best first.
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

def keyword(q):
    return ranked(bm25.get_scores(tokens(q)))

def meaning(q):
    return ranked(model.similarity(model.encode(q), E)[0].numpy())
