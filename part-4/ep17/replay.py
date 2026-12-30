"""Replay each scene's REPL lines through code.InteractiveConsole and
print exactly what Python shows. Run from the pantry/ folder."""
import code, io, sys, contextlib

SCENES = {
 "tweak": [
  'import sys; sys.path.insert(0, "..")',
  'from old_pantry import ask',
  'float(ask("Total cost?"))',
 ],
 "braces": [
  'p = \'Reply like {"total": 8.80}. Q: {q}\'',
  'p.format(q="Total cost?")',
 ],
 "vars": [
  'from prompting import load',
  't = load("total")',
  't.get_identifiers()',
 ],
 "fill": [
  'from prompting import render, PANTRY',
  'from pantry import ask',
  'p = render("total", pantry=PANTRY,',
  '           question="Total cost?")',
  '',
  'p.splitlines()[-1]',
  '"$" in p',
  'ask(p)',
 ],
 "missing": [
  't.substitute(pantry=PANTRY)',
  's = t.safe_substitute(pantry=PANTRY)',
  's.splitlines()[-1]',
 ],
 "jinja": [
  'from jinja2 import Environment, StrictUndefined',
  'env = Environment(undefined=StrictUndefined)',
  't = env.from_string("""Question: {{ q }}\n{% for i in items %}- {{ i }}\n{% endfor %}""")',
  'items = ["eggs 12", "milk 2"]',
  't.render(q="Total?", items=items)',
  't.render(items=items)',
 ],
 "braces-fix": [
  'from string import Template',
  'Template(\'Reply like {"total": 8.80}. Q: $q\').substitute(q="Total cost?")',
 ],
}

con = code.InteractiveConsole({})
for name, lines in SCENES.items():
    print("=====", name)
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            con.push(line)
        print(("... " if line.startswith(" ") else ">>> ") + line)
        sys.stdout.write(buf.getvalue())
