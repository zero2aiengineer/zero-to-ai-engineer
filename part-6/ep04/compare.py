from sentence_transformers import SentenceTransformer
from helpcentre import ids, texts, bm25_search

model = SentenceTransformer("all-MiniLM-L6-v2")
E = model.encode(texts)


def search(query, k=3):
    q = model.encode(query)
    s = model.similarity(q, E)[0]
    top = s.argsort(descending=True)[:k]
    return [(ids[i], round(s[i].item(), 3))
            for i in top]


for q in ["package arrived broken", "how do I get my cash back",
          "the download keeps failing"]:
    print(q)
    print("  BM25      ", *bm25_search(q, k=1))
    print("  embedding ", *search(q, k=1))
