"""Replay each scene's REPL lines through code.InteractiveConsole and
print exactly what Python shows."""
import code, io, sys, contextlib

SCENES = {
 "hook": [
  'from pantry import *',
  'Q',
  'ask(Q)',
 ],
 "why": [
  '18 * 3.20 / 12',
 ],
 "zero": [
  'p = Q + " Think step by step."',
  'print(ask(p))',
 ],
 "few": [
  'print(ask(EX + "\\nQ: " + Q + "\\nA:"))',
 ],
 "tags": [
  'print(STEPS)',
  'print(ask(Q + "\\n" + STEPS))',
 ],
 "extract": [
  'final(ask(Q + "\\n" + STEPS))',
  'final("USD 6.40")',
 ],
 "cost": [
  'short = send(Q)',
  'long = send(Q + "\\n" + STEPS)',
  'short.usage.output_tokens',
  'long.usage.output_tokens',
  'extra = 24 - 2',
  'extra * 1000 * 9.00 / 1_000_000',
 ],
 "builtin": [
  'r = send(Q, thinking={"type": "adaptive"})',
  '[b.type for b in r.content]',
  'r.content[0].text',
 ],
 "bytype": [
  'ask(Q, thinking={"type": "adaptive"})',
 ],
 "checks (not on screen: the arithmetic behind the subs)": [
  'import math',
  'math.ceil((30 - 12) / 12) * 3.20',
  'math.ceil((5 - 2) / 2) * 1.10',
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
