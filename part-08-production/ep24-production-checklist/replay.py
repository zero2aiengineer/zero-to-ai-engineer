"""Replay each scene's REPL lines through code.InteractiveConsole against the
running helper, and print exactly what Python shows."""
import code, io, sys, contextlib
PARTS = {
"1": {"v1": [
  'from client import *',
  'get("/healthz")',
  'ask("Where is BK-1001? I am sam@example.com")',
  'log_with(r"@")',
 ]},
"6": {"tiny": [
  'from client import *',
  'ask("Where is BK-1001?")',
  'ask("Where is BK-1001?")',
 ]},
"5": {"v1down": [
  'from client import *',
  'ask("Where is BK-1002?")   # stub stopped',
 ]},
"2": {"v2": [
  'from client import *',
  'get("/healthz")',
  'ask("Where is BK-1001? I am sam@example.com")',
  'log_with(r"BK-1001\\? I am")',
 ]},
"3": {"down": [
  'from client import *',
  'ask("Where is BK-1002?")   # stub stopped',
 ]},
"4": {"off": [
  'from client import *',
  'ask("Where is BK-1002?")   # ai_answers: false',
 ]},
}
con = code.InteractiveConsole({})
for name, lines in PARTS[sys.argv[1]].items():
    print("=====", name)
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            con.push(line)
        print(">>> " + line)
        sys.stdout.write(buf.getvalue())
