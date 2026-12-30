"""Replay each scene's REPL lines through code.InteractiveConsole and
print exactly what Python shows."""
import code, io, sys, contextlib

SCENES = {
 "wrong": [
  'from find import terms, search, tokens',
  'from chunk import by_size, by_heading',
  'from bot import ask',
  'q = "Can I return a personalised book?"',
  'for hit in search(q, [terms], k=4):\n    print(hit)\n',
 ],
 "reply": [
  'ask(q, search(q, [terms]))',
 ],
 "why": [
  'from find import model',
  'len(terms.split())',
  'tokens(terms)',
  'model.max_seq_length',
 ],
 "size": [
  'parts = by_size(terms, 60)',
  'len(parts)',
  'search(q, parts)',
  'ask(q, search(q, parts))',
 ],
 "cut": [
  'parts[9][-18:]',
  'parts[10][:44]',
 ],
 "miss": [
  'q2 = "What if you spell my name wrong?"',
  'search(q2, parts)',
  'ask(q2, search(q2, parts))',
 ],
 "overlap": [
  'lap = by_size(terms, 60, overlap=15)',
  'len(lap)',
  'search(q2, lap)',
  'ask(q2, search(q2, lap))',
 ],
 "cost": [
  'q3 = "Can I replace a lost gift card?"',
  'search(q3, lap)',
  'lap[14][:27]',
  'ask(q3, search(q3, lap))',
 ],
 "heading": [
  'secs = by_heading(terms)',
  'len(secs)',
  'secs[9][:36]',
 ],
 "headwin": [
  'search(q3, secs)',
  'ask(q3, search(q3, secs))',
  'search(q2, secs)[0]',
  'search(q, secs)[0]',
 ],
 "maxsize": [
  'from chunk import chunks',
  'max(tokens(s) for s in secs)',
  'len(chunks(terms))',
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
