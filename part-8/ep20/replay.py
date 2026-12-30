"""Replay each scene's REPL lines through code.InteractiveConsole against the
running helper and stub, and print exactly what Python shows."""
import code, io, sys, contextlib

PARTS = {
"1": {
 "traffic": [
  'from client import *',
  'r1 = ask("C002", "BK-1003", "Where is my order?")',
  'r2 = ask("C003", "BK-1004", "When will it ship?")',
  'q = "Where is my order? I am sam@example.com"',
  'rid, reply = ask("C001", "BK-1001", q)',
  'reply',
  'rate(rid, "C001", "down", "no tracking link")',
 ],
 "before": [
  'show(sent())',
 ],
 "grep": [
  'grep("sam@example.com")',
  'grep("C001", "data/events.jsonl")',
 ],
 "map": [
  'data_map()',
 ],
},
"2": {
 "after": [
  'from client import *',
  'q = "Where is my order? I am sam@example.com"',
  'rid, reply = ask("C001", "BK-1001", q)',
  'show(sent())',
 ],
 "sar": [
  'ids_for("C001")',
  'sar("C001")',
  'import os',
  'os.path.getsize("data/sar_C001.json")',
 ],
 "erase": [
  'erase("C001")',
  'sar("C001")',
 ],
 "forgot": [
  'grep("sam@example.com")',
 ],
 "fix": [
  'scrub()',
  'grep("sam@example.com")',
  'restore("data/backups/helper-2026-12-24.db")',
  'sar("C001")',
  'grep("sam@example.com")',
 ],
 "schedule": [
  'fill_history("2026-12-24", days=400)',
  'data_map()',
  'expire("2026-12-24")',
  'data_map()',
  'sorted(p.name for p in BACKUPS.glob("*.db"))[-2:]',
 ],
},
}
con = code.InteractiveConsole({})
for name, lines in PARTS[sys.argv[1]].items():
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
