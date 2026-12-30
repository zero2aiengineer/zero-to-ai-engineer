import sys, sentence_transformers as st
from helpcentre import ids, texts
bi = st.SentenceTransformer("all-MiniLM-L6-v2")
ce = st.CrossEncoder("cross-encoder/"
                     "ms-marco-MiniLM-L6-v2")
E = bi.encode(texts)              # 20 pages, once
def search(q, k=10):
    s = bi.similarity(bi.encode(q), E)[0]
    return s.argsort(descending=True)[:k]
def rerank(q, top):
    sc = ce.predict([(q, texts[i]) for i in top])
    return sorted(zip(sc.round(2), top))[::-1]
q = sys.argv[1]
for s, i in rerank(q, search(q))[:3]:
    print(ids[i], s)
