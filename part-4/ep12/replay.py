"""Replay each scene's REPL lines through code.InteractiveConsole and
print exactly what Python shows. Order matters: the stub's cache is warm
after the 'mark' scene."""
import code, io, sys, contextlib

SCENES = {
 "resend": [
  'from pantry import ask, show',
  'r = ask("How many eggs?", cache=False)',
  'r.content[0].text',
  'r.usage.input_tokens',
  'r = ask("Is there milk?", cache=False)',
  'r.usage.input_tokens',
 ],
 "bill": [
  '1000 * 2003 * 1.80 / 1_000_000',
  'round(2000 / 2003 * 100, 1)',
 ],
 "mark": [
  'show(ask("How many eggs?"))',
 ],
 "hit": [
  'show(ask("Is there milk?"))',
  'show(ask("Any rice?"))',
 ],
 "usage": [
  'u = ask("Any rice?").usage',
  'u.cache_read_input_tokens',
  'u.input_tokens',
  'total = (u.cache_read_input_tokens',
  '         + u.cache_creation_input_tokens',
  '         + u.input_tokens)',
  'total',
 ],
 "price": [
  'base = 1.80   # made-up USD per million',
  '[round(base * m, 2) for m in (1.25, 2, 0.1)]',
 ],
 "maths": [
  'M = 1_000_000',
  'plain = 100 * 2000 * 1.80 / M',
  'cache = (2000*2.25 + 99*2000*0.18) / M',
  'round(plain, 2), round(cache, 4)',
  '1.25 + 0.1, 1 + 1',
 ],
 "stable": [
  'from pantry import ask_now',
  'show(ask_now("How many eggs?"))',
  'show(ask_now("Is there milk?"))',
 ],
 "minimum": [
  'from pantry import ask_short',
  'show(ask_short("Any rice?"))',
  'show(ask_short("Any rice?"))',
 ],
}

con = code.InteractiveConsole({})
for name, lines in SCENES.items():
    print("=====", name)
    for line in lines:
        prompt = "... " if con.buffer else ">>> "
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            con.push(line)
        print(prompt + line)
        sys.stdout.write(buf.getvalue())
