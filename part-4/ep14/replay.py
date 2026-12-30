"""Replay each scene's REPL lines through code.InteractiveConsole and
print exactly what Python shows."""
import code, io, sys, contextlib

SCENES = {
 "stuff": [
  'from pantry import *',
  'len(RECEIPTS)',
  'RECEIPTS[0]',
  'prompt = "\\n".join(RECEIPTS) + "\\n" + Q',
  'n = tokens(prompt)',
  'n',
 ],
 "middle": [
  'ask(prompt)',
  'RECEIPTS[182]',
 ],
 "cost": [
  'per_call = n * 1.80 / 1_000_000',
  'round(per_call * 100_000, 2)',
 ],
 "trim": [
  'hits = [r for r in RECEIPTS if "rice" in r]',
  'hits',
  'tokens("\\n".join(hits) + "\\n" + Q)',
 ],
 "top": [
  'def build(docs, question):',
  '    top = "\\n".join(docs)',
  '    return top + "\\n\\n" + question',
  '',
  'p = build(RECEIPTS, Q)',
  'p[:22]',
  'p[-20:]',
 ],
 "last": [
  'RECEIPTS[1]',
  'RECEIPTS[-1]',
 ],
 "tags": [
  'print(wrap(183, RECEIPTS[182]))',
 ],
 "quotes": [
  'from pantry import build  # the tagged build() from the tags scene',
  'r = ask(build(hits, Q))',
  'print(r)',
  'quote = r[8:r.index("</quotes>")]',
  'quote in RECEIPTS',
 ],
 "test": [
  '[needle_test(p) for p in (0, 182, 364)]',
 ],
}

con = code.InteractiveConsole({})
for name, lines in SCENES.items():
    print("=====", name)
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            con.push(line)
        print(">>> " + line)
        sys.stdout.write(buf.getvalue())
