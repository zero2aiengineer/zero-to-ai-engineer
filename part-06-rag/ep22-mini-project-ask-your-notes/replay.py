"""Replay each scene's REPL lines through code.InteractiveConsole and
print exactly what Python shows."""
import code, io, sys, contextlib

SCENES = {
 "hook": [
  'from notes import *',
  'from rag import *',
  'grep("list grow")',
  'grep("growing")',
 ],
 "parse": [
  'len(notes)',
  'sorted(notes[0][0])',
 ],
 "chunk": [
  'len(chunks)',
  'ids[2]',
  'print(BY_ID[ids[2]]["text"][:46])',
 ],
 "twoways": [
  'vecs.shape',
  'g = "python-lists#mutable-default-arguments"',
  'q1 = ("Why does my list grow every time "\n      "I call the function?")',
  'ranks_of(q1, g)',
  'g2 = "llm-apis#a-messages-request"',
  'ranks_of("What is max_tokens?", g2)',
 ],
 "rrf": [
  'rrf(["a", "b"], ["b", "c"])',
  'round(1/61 + 1/62, 4)',
 ],
 "filter": [
  'q = "How do I fuse BM25 and cosine scores?"',
  'show(search(q, keep=everything))',
  'show(search(q))',
 ],
 "prompt": [
  'peek(prompt(q, search(q)))',
 ],
 "answer": [
  'answer, bad = ask(q)',
  'print(answer)',
  'bad',
  'ask("How do I sort a list?")',
 ],
 "eval": [
  'from evaluate import *',
  'len(qs)',
  'report(keyword)',
  'report(meaning)',
  'report(hybrid)',
 ],
 "verdict": [
  'ranks(hybrid)',
  'ranks(meaning)',
  'report(meaning, k=5)',
 ],
}

con = code.InteractiveConsole({})
for name, lines in SCENES.items():
    print("=====", name)
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            for part in line.split("\n"):
                con.push(part)
            con.push("")
        shown = line.rstrip("\n").split("\n")
        print(">>> " + shown[0])
        for s in shown[1:]:
            print("... " + s)
        sys.stdout.write(buf.getvalue())
