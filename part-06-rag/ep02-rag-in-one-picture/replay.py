"""Replay each scene's REPL lines through code.InteractiveConsole and
print exactly what Python shows."""
import code, io, sys, contextlib

SCENES = {
 "index": [
  'from rag import *',
  'pages = load_pages("help")',
  'len(pages)',
  'index = build_index(pages)',
  'sorted(index["refunds"])[:4]',
 ],
 "retrieve": [
  'q = "How many days to return a paperback?"',
  'for i, s in retrieve(q, index, k=4):\n    print(s, i)\n',
 ],
 "topk": [
  'retrieve(q, index, k=2)',
  '[i for i, s in retrieve(q, index, k=3)]',
 ],
 "augment": [
  'ids = ["refunds", "returns-books-2025"]',
  'p = augment(q, ids, pages)',
  'for line in p.splitlines(): print(line[:40])\n',
 ],
 "generate": [
  'generate(p)',
 ],
 "trace": [
  'ask(q, index, pages)',
 ],
 "fix": [
  'pages = {i: p for i, p in pages.items()\n         if p.get("status") != "archived"}\n',
  'index = build_index(pages)',
  'len(index)',
  'ask(q, index, pages)',
 ],
 "miss": [
  'q2 = "How long does delivery to Spain take?"',
  'ask(q2, index, pages)',
  '"long" in index["returns-books"]',
 ],
}

con = code.InteractiveConsole({})
for name, lines in SCENES.items():
    print("=====", name)
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            for sub in line.split("\n"):
                con.push(sub)
        first, *rest = line.rstrip("\n").split("\n")
        print(">>> " + first)
        for r in rest:
            print("... " + r)
        sys.stdout.write(buf.getvalue())
