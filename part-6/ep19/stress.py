"""Not shown on screen. Repeat the whole edit-and-sync 30 times per way of
writing, and count runs where a page is missing from query() results.
  mixed: one upsert() call holding the new id and the changed id
  loop:  one upsert() per page (what sync() in helpsync.py does)
"""
import sys, io, contextlib
sys.path.insert(0, ".")
import helpsync as h

N = 30
for mode in ("mixed", "loop"):
    misses = 0
    for _ in range(N):
        h.db.delete_collection("help")
        h.col = h.db.create_collection("help", configuration={"hnsw": {"space": "cosine"}})
        h.fresh_site(); h.first_build(); h.edit_site()
        if mode == "loop":
            with contextlib.redirect_stdout(io.StringIO()):
                h.sync()
        else:
            pages, old = h.load(), h.stored()
            new, changed, removed = h.plan(pages, old)
            ids = new + changed
            texts = [pages[i]["text"] for i in ids]
            h.col.upsert(ids=ids, embeddings=h.embed(texts), documents=texts,
                         metadatas=[h.meta(pages[i], 2 if i in old else 1) for i in ids])
            h.col.delete(ids=removed)
        got = h.col.query(query_embeddings=h.embed(["Can you gift wrap my order?"]),
                          n_results=25)["ids"][0]
        misses += len(got) != h.col.count()
    print(f"{mode}: {misses} of {N} runs had a page missing from query()")
