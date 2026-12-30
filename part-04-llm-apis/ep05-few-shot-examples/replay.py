"""Replay each scene's REPL lines through code.InteractiveConsole and
print exactly what Python shows."""
import code, io, sys, contextlib

SCENES = {
 "drift": [
  'from pantry import *',
  'for m in MSGS:',
  '    print(route(m))',
  '',
 ],
 "why": [
  'reply = "Intent: restock. Item: rice."',
  'intent, item = reply.split(" | ")',
 ],
 "zero": [
  'route(MSGS[0])',
 ],
 "few": [
  '[route(m, EXAMPLES) for m in MSGS]',
 ],
 "tags": [
  'EXAMPLES.count("<example>")',
 ],
 "relevant": [
  'route(MSGS[0], FILMS)',
  'route(MSGS[0], EXAMPLES)',
 ],
 "diverse": [
  'route(MSGS[1], SAME)',
  'route(MSGS[1], EXAMPLES)',
 ],
 "check": [
  'parse("price | eggs")',
  'parse("buy | eggs")',
 ],
 "cost": [
  'a = send(MSGS[0]).usage',
  'b = send(MSGS[0], EXAMPLES).usage',
  'a.input_tokens, b.input_tokens',
  'round(46 * 100_000 * 1.80 / 1_000_000, 2)',
 ],
}

con = code.InteractiveConsole({})
for name, lines in SCENES.items():
    print("=====", name)
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            more = con.push(line)
        print(("... " if line.startswith(" ") or line == "" else ">>> ") + line)
        sys.stdout.write(buf.getvalue())
