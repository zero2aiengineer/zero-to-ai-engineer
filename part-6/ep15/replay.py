"""Replay each scene's REPL lines through code.InteractiveConsole and
print exactly what Python shows."""
import code, io, sys, contextlib

SCENES = {
 "hook": [
  'import json',
  'from helpcentre import pages, search',
  'from measure import *',
  'R = json.load(open("replies_ep15.json"))["replies"]',
  'A, B, C, D = R["A"], R["B"], R["C"], R["D"]',
  'q = ("How many days do I have to "\n     "return a paperback?")',
  'search(q)',
 ],
 "claims": [
  'for c in split_claims(A):\n    print(c)\n',
  'len(split_claims(B))',
 ],
 "verdicts": [
  'top = [p for p, _ in search(q)]',
  'context = "\\n\\n".join(pages[p] for p in top)',
  'claims = split_claims(A)',
  'print(judge(claims, context))',
  'verdicts(claims, context)',
 ],
 "score": [
  'faithfulness(A, context)',
  'faithfulness(B, context)',
 ],
 "gen": [
  'for g in gen_questions(B):\n    print(g)\n',
 ],
 "cosine": [
  'cosines(q, gen_questions(B))',
  'relevance(q, B)',
  'cosines(q, gen_questions(A))',
  'relevance(q, A)',
 ],
 "limit": [
  'relevance(q, C)',
  'relevance(q, A)',
 ],
 "grid": [
  'for k in "CABD":\n    a = R[k]\n    print(k, faithfulness(a, context),\n          relevance(q, a))\n',
 ],
 "world": [
  'pages["delivery-uk"][:44]',
  'faithfulness(D, context)',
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
