"""Replay each scene's REPL lines through code.InteractiveConsole and
print exactly what Python shows."""
import code, io, sys, contextlib

SCENES = {
 "vague": [
  'from pantry import ask, send, check, PROMPT',
  'reply = ask("Tell me about the pantry.")',
  'print(reply)',
 ],
 "guess": [
  'round(3.20 + 1.10 + 4.50, 2)',
  'round(12*3.20 + 2*1.10 + 4.50, 2)',
 ],
 "why": [
  'reply = "About USD 8.80."',
  'float(reply)',
 ],
 "task": [
  'ask("Add up what the pantry cost, in USD.")',
 ],
 "context": [
  'p = "Add up what the pantry cost, in USD. "',
  'p += "Each price is for the whole line."',
  'ask(p)',
 ],
 "audience": [
  'p += " Reader: a busy shopper on a phone."',
  'ask(p)',
 ],
 "format": [
  'reply = ask(PROMPT)',
  'reply',
  'float(reply)',
 ],
 "length": [
  'p += " One sentence, under 15 words."',
  'ask(p)',
  'r = send(p, max_tokens=5)',
  'r.stop_reason',
  'r.content[0].text',
 ],
 "unsure": [
  'ask("How much flour is left?")',
  'q = "How much flour is left?\\n" + PROMPT',
  'ask(q)',
 ],
 "test": [
  'check("8.80")',
  'check("About USD 8.80.")',
  'check("NOT IN LIST")',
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
