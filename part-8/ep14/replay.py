"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows."""
import code, io, sys, contextlib, os, pathlib
for f in ("prompts.db", "helper.log"):
    pathlib.Path(f).unlink(missing_ok=True)
pathlib.Path("prompt.txt").write_text(open("prompts.py").read().split('"""')[1])

SCENES = {
 "edit": [
  'from service import *',
  'srv = serve()',
  'ask_via("/ask/file", "Where is BK-1004?")',
  'from prompts import V2',
  'open("prompt.txt", "w").write(V2)',
  'ask_via("/ask/file", "Where is BK-1004?")',
 ],
 "who": [
  'last_log()',
  'print(open("prompt.txt").read())',
 ],
 "versions": [
  'from registry import Registry',
  'from prompts import V1, V2',
  'reg = Registry("prompts.db")',
  'reg.register("helper", V1, "first release")',
  'reg.register("helper", V2, "warmer tone")',
  'reg.versions("helper")',
  'reg.db.execute("UPDATE versions SET text = \'x\'")',
 ],
 "diff": [
  'print("\\n".join(reg.diff("helper", 1, 2)))',
 ],
 "alias": [
  'reg.set_alias("helper", "production", 1)',
  'reg.set_alias("helper", "candidate", 2)',
  'reg.get("helper", "production")[0]',
  'reg.get("helper", "candidate")[0]',
 ],
 "service": [
  'ask_v("Where is BK-1004?")',
  'last_log()',
 ],
 "gate": [
  'from gate import promote',
  'promote(reg, "helper", 2, "production")',
 ],
 "pass": [
  'from prompts import V3',
  'reg.register("helper", V3, "warm, data rule")',
  'promote(reg, "helper", 3, "production")',
  'ask_v("Where is BK-1004?")',
 ],
 "rollback": [
  'ask_v("Is Maps of the Sea in stock?")',
  'import time',
  't0 = time.perf_counter()',
  'reg.set_alias("helper", "production", 1)',
  'round(time.perf_counter() - t0, 3)',
  'ask_v("Is Maps of the Sea in stock?")',
  'last_log()',
  'reg.moves("helper", "production")',
 ],
 "learn": [
  'from gate import CASES',
  'q = "Is Maps of the Sea in stock?"',
  'more = CASES + [{"q": q, "must": ["2027-01-08"]}]',
  'promote(reg, "helper", 3, "production", more)',
  'promote(reg, "helper", 1, "production", more)',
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
            if "\n" in line:
                con.push("")
        print(">>> " + line.replace("\n", "\n... "))
        sys.stdout.write(buf.getvalue())
con.push("srv.should_exit = True")
import time; time.sleep(0.5)
