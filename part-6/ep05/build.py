"""Embed the help pages once and save them in a Chroma database on disk."""
import chromadb
import sentence_transformers as st
from help import ids, texts, metas

model = st.SentenceTransformer("all-MiniLM-L6-v2")
db = chromadb.PersistentClient("helpdb")
col = db.get_or_create_collection("help",
    configuration={"hnsw": {"space": "cosine"}})
col.add(ids=ids, embeddings=model.encode(texts),
        documents=texts, metadatas=metas)
print(col.count())
