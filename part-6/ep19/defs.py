# Code cards from RAG #19 that run in the session (replay.py runs them silently).
CARDS = {
 "ignored": '''new = load()["contact"]["text"]
col.add(ids=["contact"],
        embeddings=embed([new]),
        documents=[new])''',
 "version": '''def bump(i):
    if i in old:
        return old[i]["version"] + 1
    return 1
vers = {i: bump(i) for i in new + changed}''',
 "upsert": '''for i in new + changed:
    p = pages[i]
    col.upsert(ids=[i],
               embeddings=embed([p["text"]]),
               documents=[p["text"]],
               metadatas=[meta(p, vers[i])])''',
 "delete": '''col.delete(ids=removed)''',
}
