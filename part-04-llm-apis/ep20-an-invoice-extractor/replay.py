"""Replay each scene's REPL lines through code.InteractiveConsole and
print exactly what Python shows."""
import code, io, sys, contextlib

SCENES = {
 "layouts": [
  'print(open("green-farm.txt").read())',
  'print(open("hill-dairy.txt").read())',
 ],
 "regex": [
  'import re',
  'pat = r"Total: USD ([\\d.]+)"',
  'g = open("green-farm.txt").read()',
  're.search(pat, g).group(1)',
  'h = open("hill-dairy.txt").read()',
  'print(re.search(pat, h))',
 ],
 "misread": [
  'print(open("bean-barn.txt").read())',
  'round(37.00 + 21.60, 2)',
 ],
 "files": [
  'from invoices import *',
  'len(FILES), FILES[-1]',
  'open("rice-co.pdf", "rb").read(5)',
 ],
 "blocks": [
  'content("green-farm.txt")["type"]',
  'content("rice-co.pdf")["type"]',
  'b = content("rice-co.pdf")',
  'b["type"], b["source"]["media_type"]',
 ],
 "schema": [
  'list(Invoice.model_fields)',
  'Invoice.model_json_schema()["properties"]["date"]',
 ],
 "parse": [
  'inv = extract("green-farm.txt")',
  'inv.number, inv.total',
  'inv.lines[1]',
 ],
 "pdf": [
  'rice = extract("rice-co.pdf")',
  'rice.supplier, rice.date, rice.total',
 ],
 "check": [
  '0.1 + 0.2',
  'check(inv)',
  'check(rice)',
 ],
 "caught": [
  'bean = extract("bean-barn.txt")',
  'bean.total',
  'check(bean)',
 ],
 "truth": [
  'list(TRUTH)',
  'TRUTH["hill-dairy.txt"]["date"]',
 ],
 "score": [
  'hill = extract("hill-dairy.txt")',
  'check(hill)',
  's = score(hill, TRUTH["hill-dairy.txt"])',
  's["date"], hill.date',
  'score(hill, TRUTH["hill-dairy.txt"])',
 ],
 "tally": [
  'res = {f: score(extract(f), TRUTH[f])',
  '       for f in FILES}',
  '',
  'n = sum(sum(r.values()) for r in res.values())',
  'n, len(FILES) * len(FIELDS)',
  '[(f, k) for f, r in res.items() for k, ok in r.items() if not ok]',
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
