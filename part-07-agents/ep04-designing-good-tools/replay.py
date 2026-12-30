"""Replay each scene's REPL lines through code.InteractiveConsole and
print exactly what Python shows."""
import code, io, sys, contextlib

SCENES = {
 "ask": [
  'from tools import *',
  'from agent import agent, Q',
  '"description" in BAD',
 ],
 "fail": [
  'print(agent(Q, BAD))',
 ],
 "dump": [
  'out, err = run_bad({"ref": "BK-1004"})',
  'list(json.loads(out))',
  'len(out)',
  'out.count("@example.com")',
 ],
 "name": [
  'bool(re.fullmatch(NAME_RULE, "get order"))',
  'bool(re.fullmatch(NAME_RULE, GOOD["name"]))',
 ],
 "describe": [
  'GOOD["description"].count(". ") + 1',
 ],
 "validate": [
  'def why(a):\n    errs = check.iter_errors(a)\n    return [e.message for e in errs]',
  'why({"order_id": "BK-1004"})',
  'why({})',
  'why({"order_id": "1004"})',
 ],
 "output": [
  'g, err = run_good({"order_id": "BK-1004"})',
  'for k, v in json.loads(g).items():\n    print(k, v)',
  'len(g), len(out)',
  'round(len(out) / len(g))',
 ],
 "error": [
  'run_bad({"q": "1004"})',
  'msg, err = run_good({"order_id": "1004"})',
  'msg',
  'r = run_good({"order_id": "BK-1404"})',
  'json.loads(r[0])["error"]',
 ],
 "retry": [
  'print(agent(Q, GOOD))',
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
