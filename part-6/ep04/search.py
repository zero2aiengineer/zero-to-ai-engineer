import sys
import sentence_transformers as st
from helpcentre import ids, texts

model = st.SentenceTransformer("all-MiniLM-L6-v2")
E = model.encode(texts)          # 20 pages, once

def search(query, k=3):
    q = model.encode(query)
    s = model.similarity(q, E)[0]  # cosine
    top = s.argsort(descending=True)[:k]
    return [(ids[i], round(s[i].item(), 3))
            for i in top]

for hit in search(sys.argv[1]):
    print(hit)
