"""Replay each scene's REPL lines through code.InteractiveConsole and
print exactly what Python shows. Usage: replay.py main | persist"""
import code, io, sys, contextlib

MAIN = {
 "gone": [
  'from sentence_transformers import (\n    SentenceTransformer)\n',
  'from help import ids, texts, metas',
  'name = "all-MiniLM-L6-v2"',
  'model = SentenceTransformer(name)',
  'vecs = model.encode(texts)',
  'vecs.shape',
 ],
 "bare": [
  'vecs[0][:3].round(3)',
  'len(vecs[0])',
 ],
 "every": [
  'q = model.encode("Is shipping free?")',
  'sims = vecs @ q',
  'len(sims)',
  'ids[sims.argmax()]',
 ],
 "collection": [
  'import chromadb',
  'client = chromadb.Client()',
  'cfg = {"hnsw": {"space": "cosine"}}',
  'col = client.create_collection(\n    "help", configuration=cfg)\n',
  'col.count()',
 ],
 "add": [
  'col.add(ids=ids, embeddings=vecs,\n        documents=texts, metadatas=metas)\n',
  'col.count()',
  'col.add(ids=[ids[0]], embeddings=vecs[:1])',
  'col.count()',
 ],
 "query": [
  'uk = "How long does UK delivery take?"',
  'res = col.query(\n    query_embeddings=model.encode([uk]),\n    n_results=3)\n',
  'top = res["ids"][0]',
  'dist = res["distances"][0]',
  'for i, d in zip(top, dist):\n    print(i, round(d, 3))\n',
 ],
 "meta": [
  'r = "Can I return a book after 3 weeks?"',
  'res = col.query(\n    query_embeddings=model.encode([r]),\n    n_results=2)\n',
  'for m in res["metadatas"][0]:\n    print(m["id"], m["updated"])\n',
  '[round(d, 3) for d in res["distances"][0]]',
 ],
 "same": [
  'e = model.encode(uk)',
  'sims = vecs @ e',
  'ids[sims.argmax()]',
  'round(1 - float(sims.max()), 3)',
 ],
 "knobs": [
  'h = col.configuration["hnsw"]',
  'h["space"], h["max_neighbors"]',
  'h["ef_construction"], h["ef_search"]',
 ],
}
PERSIST = {
 "persist": [
  'import chromadb',
  'client = chromadb.PersistentClient("helpdb")',
  'col = client.get_collection("help")',
  'col.count()',
 ],
}

con = code.InteractiveConsole({})
for name, lines in (PERSIST if sys.argv[-1] == "persist" else MAIN).items():
    print("=====", name)
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            for part in line.split("\n"):
                con.push(part)
        shown = line.split("\n")
        print(">>> " + shown[0])
        for s in shown[1:]:
            print("... " + s)
        sys.stdout.write(buf.getvalue())
