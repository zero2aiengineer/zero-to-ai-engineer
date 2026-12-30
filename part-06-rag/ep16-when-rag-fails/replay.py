"""Replay each scene's REPL lines through code.InteractiveConsole and
print exactly what Python shows."""
import code, io, sys, contextlib

SCENES = {
 "hook": [
  'from rag import *',
  'q = "How long does delivery to Spain take?"',
  'answer(q)',
 ],
 "fp1": [
  'q = "Do you deliver on Sundays?"',
  'show(embed(q))',
  '[p for p in ids if "sunday" in PAGES[p].lower()]',
  'answer(q)',
 ],
 "floor": [
  'embed("Do you deliver on Sundays?", k=1)',
  'embed("Who pays import tax?", k=1)',
 ],
 "fp2": [
  'q = "How long does delivery to Spain take?"',
  'show(bm25(q, k=3))',
  'gold = "delivery-international"',
  'rank_of(gold, bm25(q, k=20))',
 ],
 "fp3": [
  'hits = embed(q, k=3)',
  'show(hits)',
  '[words(p) for p, _ in hits]',
  'fit(hits)',
 ],
 "fp4": [
  'q = ("How many days do I have "\n     "to return a paperback?")',
  'fit(embed(q, k=3))',
  'answer(q)',
 ],
 "fp5": [
  'q = "List the delivery prices as a table."',
  'fit(embed(q, k=3))',
  'r = answer(q)',
  'print(r)',
  'is_table(r)',
 ],
 "fp6": [
  'q = "How do I return something?"',
  'fit(embed(q, k=3))',
  'answer(q)',
 ],
 "fp7": [
  'q = "What are the key points about gift cards?"',
  'fit(embed(q, k=3))',
  'r = answer(q)',
  'print(r)',
  '"delivery" in r, "cash" in r',
 ],
 "split": [
  'qs = [\n    "How long are gift cards valid?",\n    "Can I pay for delivery with a gift card?",\n    "Can I swap my gift card for money?"]',
  'for q in qs:\n    print(embed(q, k=1))\n',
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
        shown = line.rstrip("\n").split("\n")
        print(">>> " + shown[0])
        for s in shown[1:]:
            print("... " + s)
        sys.stdout.write(buf.getvalue())
