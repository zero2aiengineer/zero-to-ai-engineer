"""Replay each scene's REPL lines through code.InteractiveConsole and
print exactly what Python shows."""
import code, io, sys, contextlib

SCENES = {
 "ask": [
  'from help import pages, search',
  'from bot import ask, build',
  'from tokens import count',
  'q = "Can I return a book after 3 weeks?"',
  'ask(q)',
 ],
 "code": [
  'ask("What does error BK-1042 mean?")',
 ],
 "recent": [
  'pages["returns-books"]["updated"]',
  'pages["known-issues"]["updated"]',
 ],
 "prompt": [
  'page = pages["returns-books"]',
  'ask(q, [page])',
 ],
 "paste": [
  'everything = list(pages.values())',
  'len(everything)',
  'count(build(q, everything))',
 ],
 "cost": [
  'PRICE = 1.80 / 1_000_000',
  'DAY = 10_000',
  'n = count(build(q, everything))',
  'round(n * DAY * PRICE, 2)',
 ],
 "clash": [
  'ask(q, everything)',
 ],
 "retrieve": [
  'b = "What does error BK-1042 mean?"',
  'for page, score in search(b):\n    print(page, score)\n',
 ],
 "augment": [
  'top = [pages[i] for i, _ in search(b)]',
  'count(build(b, top))',
  'count(build(b, everything))',
  'ask(b, top)',
  'round(count(build(b, top)) * DAY * PRICE, 2)',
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
