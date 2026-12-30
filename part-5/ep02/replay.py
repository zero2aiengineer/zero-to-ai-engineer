"""Replay each scene's REPL lines through code.InteractiveConsole and
print exactly what Python shows."""
import code, io, sys, contextlib, os
sys.path.insert(0, os.getcwd())

SCENES = {
 "ship": [
  'import json',
  'v2 = json.load(open("replies_v2.json"))',
  'v2["c02"]',
  'v2["c05"]',
 ],
 "nobody": [
  'v2["c08"]',
 ],
 "ask-again": [
  'f = open("runs_c09_v1.json")',
  'runs = json.load(f)["runs"]',
  '["next working day" in r for r in runs]',
  'runs[3]',
 ],
 "odds": [
  'ok = 4 / 5',
  'round(ok ** 2, 2)',
  'round(ok ** 10, 2)',
 ],
 "fix": [
  'from evals import *',
  'v1 = json.load(open("replies_v1.json"))',
   'v2["c02"]',
  'passed(cases[1], v1), passed(cases[1], v2)',
 ],
 "spot": [
  'for c in [cases[1], cases[4]]:',
  '    print(c["id"], passed(c, v2))',
  '',
 ],
 "leak": [
   'v2["c07"]',
  'passed(cases[6], v2), passed(cases[7], v2)',
 ],
 "run-all": [
  'len(cases)',
  'score(v1), score(v2)',
 ],
 "per-case": [
  'for c in cases:',
  '    a, b = passed(c, v1), passed(c, v2)',
  '    if a != b: print(c["id"], a, b)',
  '',
 ],
 "v3": [
  'v3 = json.load(open("replies_v3.json"))',
  'score(v3)',
  'fails(v1), fails(v3)',
 ],
}
con = code.InteractiveConsole()
for name, lines in SCENES.items():
    print(f"=== {name}")
    for ln in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            more = con.push(ln)
        print(("... " if ln.startswith(" ") or ln == "" else ">>> ") + ln)
        if buf.getvalue():
            print(buf.getvalue(), end="")
