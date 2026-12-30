"""Replay each scene's REPL lines through code.InteractiveConsole and
print exactly what Python shows. Usage: replay.py naive|rest"""
import code, io, sys, contextlib, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE]
os.chdir(HERE)

PHASES = {
 "naive": {
  "naive": [
   'from client import ask',
   'r = ask("C001", "BK-1001", "Can I return it?")',
   'r["reply"]',
   'print(open("app.log").read())',
  ],
  "leak": [
   'r = ask("C002", "BK-1003", "Where is it?")',
   'r = ask("C003", "BK-1004", "Any news?")',
   'from logs import EMAIL',
   'EMAIL.findall(open("app.log").read())',
  ],
  "blind": [
   'log = open("app.log").read()',
   '"help-v3" in log',
   '"latency" in log',
   'len(log.splitlines())',
  ],
 },
 "rest": {
  "jsonlog": [
   'from client import ask',
   'r = ask("C001", "BK-1001", "Can I return it?")',
   'from logs import events',
   'for k, v in events()[0].items(): print(k, v)',
  ],
  "reqid": [
   'rs = [ask("C003", "BK-1004", "Any news?")\n      for _ in range(9)]',
   'bad = [r for r in rs\n       if r["reply"].startswith("Sorry")]',
   'rid = bad[0]["request_id"]',
   'rid',
   'e = {e["request_id"]: e for e in events()}[rid]',
   'e["outcome"], e["api_request_id"]',
  ],
  "query": [
   'from collections import Counter',
   'Counter(e["outcome"] for e in events())',
   'sum(e.get("output_tokens", 0) for e in events())',
   'max(e["latency_ms"] for e in events())',
  ],
  "redact": [
   'from logs import redact',
   'redact("Mail sam@example.com, ring 07700 900123")',
   'redact("Card 4000 1234 5678 9010")',
  ],
  "miss": [
   'redact("sam at example dot com")',
   'redact("Sam Patel, BK-1001")',
   'redact("ISBN 9780000000011")',
  ],
  "owasp": [
   'from logs import EMAIL',
   'EMAIL.findall(open("events.jsonl").read())',
  ],
  "sample": [
   'from logs import sampled',
   'sum(sampled(f"req_{i:05d}") for i in range(1000))',
   'sampled("req_00042") == sampled("req_00042")',
  ],
  "retention": [
   'from logs import open_db, fill_history, purge',
   'db = open_db("history.db")',
   'fill_history(db, "2026-12-24", days=90)',
   'purge(db, "2026-12-24", days=30)',
   'q = "SELECT COUNT(*), MIN(day) FROM payloads"',
   'db.execute(q).fetchone()',
  ],
 },
}

con = code.InteractiveConsole({})
for name, lines in PHASES[sys.argv[1]].items():
    print("=====", name)
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            for part in line.split("\n"):
                more = con.push(part)
            if more:
                con.push("")
        print(">>> " + line.replace("\n", "\n... "))
        out = buf.getvalue()
        if out:
            print(out, end="")
