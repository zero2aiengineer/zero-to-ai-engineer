"""Replay each scene's REPL lines through code.InteractiveConsole and
print exactly what Python shows."""
import code, io, sys, contextlib

SCENES = {
 "lost": [
  'from find import terms, parts, bm25, embed, rank_of',
  'from context import PROMPT, context, contextualise',
  'from bot import ask',
  'len(parts)',
  'q = "How long does standard UK delivery take?"',
  'bm25(q, parts)',
  'rank_of(6, bm25(q, parts, k=17))',
 ],
 "reply": [
  'ask(q, bm25(q, parts))',
 ],
 "why": [
  'parts[5][-27:]',
  'parts[6][:33]',
 ],
 "prompt": [
  'p = PROMPT.format(doc=terms, chunk=parts[6])',
  'len(p.split())',
 ],
 "context": [
  'context(terms, parts[6])',
  'from textwrap import fill',
  'print(fill(context(terms, parts[6]), 44))',
 ],
 "prepend": [
  'ctxd = contextualise(terms, parts)',
  'len(ctxd)',
  'ctxd[6].endswith(parts[6])',
 ],
 "bm25": [
  'bm25(q, ctxd)',
  'rank_of(6, bm25(q, ctxd, k=17))',
  'ask(q, bm25(q, ctxd))',
 ],
 "embed": [
  'q2 = "What if you spell my name wrong?"',
  'embed(q2, parts)',
  'rank_of(10, embed(q2, parts, k=17))',
  'embed(q2, ctxd)',
  'ask(q2, embed(q2, ctxd))',
 ],
 "measure": [
  'import json',
  'tests = json.load(open("questions.json"))',
  'len(tests)',
  'def top1(search, chunks):\n    hits = 0\n    for q, g in tests:\n        top = search(q, chunks, k=1)[0][0]\n        hits += top == f"terms#{g}"\n    return hits\n',
  'top1(bm25, parts), top1(bm25, ctxd)',
  'top1(embed, parts), top1(embed, ctxd)',
 ],
 "cost": [
  'prompts = [PROMPT.format(doc=terms, chunk=c)\n           for c in parts]\n',
  'sum(len(p.split()) for p in prompts)',
  'len(terms.split())',
  'len(terms.split()) * len(parts)',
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
        shown = line.split("\n")
        print(">>> " + shown[0])
        for s in shown[1:]:
            print("... " + s)
        sys.stdout.write(buf.getvalue())
