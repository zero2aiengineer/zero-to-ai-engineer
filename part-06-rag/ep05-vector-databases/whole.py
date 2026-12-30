import chromadb
import sentence_transformers as st
from help import ids, texts, metas
model = st.SentenceTransformer("all-MiniLM-L6-v2")
db = chromadb.PersistentClient("helpdb")
col = db.get_or_create_collection("help",
    configuration={"hnsw": {"space": "cosine"}})
if col.count() == 0:  # embed once
    col.add(ids=ids, embeddings=model.encode(texts),
            documents=texts, metadatas=metas)
q = model.encode(["How long does UK delivery take?"])
res = col.query(query_embeddings=q, n_results=3)
print(res["ids"][0])
