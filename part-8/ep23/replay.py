"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows."""
import code, io, sys, contextlib, pathlib
for f in ("registry.db", "card.md"):
    pathlib.Path(f).unlink(missing_ok=True)
from seed import seed
seed()

SCENES = {
 "ask": [
  'from app import serve',
  'srv = serve()',
  'from client import ask, get',
  'ask("Can I return a book I have not read?")',
  'get("/about")',
  'get("/card")',
 ],
 "scattered": [
  '"owner" in open("app.py").read()',
  'import pathlib',
  'sorted(p.name for p in pathlib.Path("evidence").iterdir())',
  'open("evidence/evals_ep17.out").read().splitlines()[-2]',
  'open("evidence/guardrail_ep06.out").read().splitlines()[-2]',
 ],
 "purpose": [
  'from make_card import build, section',
  'card = build()',
  'section(card, "Intended use")',
  'section(card, "Out of scope")',
 ],
 "data": [
  'section(card, "Data")',
 ],
 "evals": [
  'section(card, "Evals")',
 ],
 "limits": [
  'section(card, "Known limits")',
 ],
 "owners": [
  'section(card, "Owners")',
  'section(card, "Operations")',
  'section(card, "Review")',
 ],
 "provider": [
  'section(card, "Model")',
 ],
 "generate": [
  'from ci import run',
  'run("make_card.py")',
  'run("check_card.py")',
  'code, text = get("/card")',
  'code, text.splitlines()[:2]',
  'len(text.splitlines())',
 ],
 "stale": [
  'import time; time.sleep(1.1)',
  'from registry import Registry',
  'reg = Registry("registry.db")',
  'p5 = "[prompt help-v5] Be brief."',
  'v = reg.register("help", p5, "shorter")',
  'reg.set_alias("help", "production", v)',
  'ask("Can I return a book I have not read?")["prompt"]',
  'run("check_card.py")',
 ],
 "fixed": [
  'run("make_card.py")',
  'run("check_card.py")',
  'card = get("/card")[1]',
  '[l for l in card.splitlines() if "ran on" in l]',
  'run("check_card.py", "2027-04-01")',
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
        print(">>> " + line.replace("\n", "\n... "))
        sys.stdout.write(buf.getvalue())
con.push("srv.shutdown()")
