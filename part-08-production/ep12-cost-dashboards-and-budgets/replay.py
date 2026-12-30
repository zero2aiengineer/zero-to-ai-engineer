"""Replay every REPL line shown in Production #12 against the running helper.
Usage: replay.py week|budget"""
import code, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(HERE)
WEEK = [
    "from client import ask, get",
    "import sqlite3; db = sqlite3.connect('logs.db')",
    "from costs import cost, by",
    "W = \"ts < '2026-12-24'\"",
    "by(db, 'substr(ts,1,10)', W)",
    "r = ask('C003', 'recommend', 'Cosy read?')",
    "r",
    "LAST = 'SELECT * FROM calls ORDER BY ts DESC'",
    "db.execute(LAST).fetchone()",
    "N = f'SELECT COUNT(*) FROM calls WHERE {W}'",
    "db.execute(N).fetchone()",
    "u = {'input_tokens': 4500, 'output_tokens': 480,",
    "     'cache_creation_input_tokens': 0,",
    "     'cache_read_input_tokens': 0}",
    "",
    "h = dict(u, input_tokens=300, output_tokens=150,",
    "         cache_read_input_tokens=1800)",
    "",
    "cost(u)  # the recommend call above",
    "cost(h)  # a help call, mostly cached",
    "by(db, 'feature', W)",
    "by(db, 'customer', W)",
    "by(db, 'prompt_version', W)",
    "print(get('/dashboard.txt'))",
    "by(db, 'feature', \"ts < '2026-12-20'\")",
    "A = \"ts >= '2026-12-20' AND \" + W",
    "by(db, 'feature', A)",
    "Q = '''SELECT prompt_version, COUNT(*),",
    "  ROUND(AVG(input_tokens)), ROUND(AVG(output_tokens))",
    "  FROM calls WHERE feature = 'recommend' AND ts < '2026-12-24'",
    "  GROUP BY 1'''",
    "db.execute(Q).fetchall()",
]
BUDGET = [
    "from client import ask",
    "for i in range(1, 8):",
    "    r = ask('C003', 'recommend', 'Cosy read?')",
    "    print(i, r['mode'])",
    "",
    "r['reply']",
    "ask('C001', 'order', 'BK-1002')['reply']",
    "from costs import connect, spend",
    "spend(connect('test.db'), '2026-12-24')",
]
con = code.InteractiveConsole()
more = False
for line in {"week": WEEK, "budget": BUDGET}[sys.argv[1]]:
    print(("... " if more else ">>> ") + line)
    more = con.push(line)
