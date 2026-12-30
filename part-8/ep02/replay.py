"""Replay every REPL line shown in Production #2 against the running service."""
import code, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
LINES = [
    "from client import ask",
    "Q = ('How long will international '\n     'delivery take for BK-1003?')",
    "ask(Q, token='wrong')",
    "code, body = ask('x' * 600)",
    "code, body['error']",
    "status, out = ask(Q)",
    "print(status, out['rid'])",
    "print(out['reply'])",
    "for s in out['spans']: print(*s)",
    "out['total_ms']",
    "status, out = ask(Q)",
    "for s in out['spans']: print(*s)",
    "out['total_ms']",
    "ask('Where is my order BK-1001?')[1]['reply']",
    "import sqlite3",
    "db = sqlite3.connect('helper.db')",
    "sql = 'SELECT rid, prompt, model_calls FROM answers'",
    "db.execute(sql).fetchone()",
    "sql = 'SELECT customer, reply FROM answers'",
    "db.execute(sql).fetchone()",
    "db.execute('SELECT COUNT(*) FROM answers').fetchone()",
]
con = code.InteractiveConsole()
for line in LINES:
    first, *more = line.split("\n")
    print(">>> " + first)
    for m in more:
        print("... " + m)
    for part in line.split("\n"):
        con.push(part)
    if line.startswith("for "):
        con.push("")
