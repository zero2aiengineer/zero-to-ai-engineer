"""Replay each scene's REPL lines through code.InteractiveConsole and
print exactly what Python shows."""
import code, io, sys, contextlib

SCENES = {
 "hook": [
  'from fit import *',
  'from bot import ask, build',
  'len(everything)',
  'b = "What does error BK-1042 mean?"',
  'ask(b, everything)',
 ],
 "leak": [
  'g = "Can I get a goodwill refund?"',
  'ask(g, everything)',
  'pages["staff-refund-limits"]["audience"]',
 ],
 "count": [
  'from tokens import count',
  'n = count(build(b, everything))',
  'n',
 ],
 "fit": [
  '200_000 // n',
 ],
 "cost": [
  'top = [pages[i] for i, _ in search(b)]',
  'k = count(build(b, top))',
  'k',
  'per_day(n), per_day(k)',
 ],
 "cache": [
  'per_day(n, usd_per_m=0.18)',
 ],
 "middle": [
  'position("known-issues", everything)',
 ],
 "order": [
  'best = ranked(b)',
  'position("known-issues", best)',
  'count(build(b, best)) == n',
 ],
 "filter": [
  'safe = for_customers(everything)',
  'len(safe), count(build(g, safe))',
  'ask(g, safe)',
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
