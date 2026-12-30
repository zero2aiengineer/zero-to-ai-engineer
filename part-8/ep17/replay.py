"""Replay every REPL line shown in Production #17 against the running helper.
Usage: replay.py live|week|eval3|eval4"""
import code, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(HERE)
LINES = {
    "live": [
        "from client import post, ask",
        "q = 'Can I send back a book I bought?'",
        "post('/ask', session='s1', question=q)",
        "post('/feedback', request_id='rq-0001', rating='down')",
        "post('/feedback', request_id='rq-9999', rating='down')",
        "post('/feedback', request_id='rq-0001', rating='meh')",
        "ask('s2', 'How do I send this paperback back?')['request_id']",
        "ask('s2', 'Can I return a hardback?')['request_id']",
        "ask('s3', q)['request_id']",
        "ask('s3', 'Let me talk to a person')['request_id']",
        "r = ask('s4', q, channel='email')",
        "r['reply']",
        "fix = 'You can return physical books within 30 days. Print a free returns label from your account.'",
        "post('/send', request_id=r['request_id'], text=fix)",
    ],
    "week": [
        "import sqlite3; db = sqlite3.connect('week.db')",
        "from analyse import *",
        "response_rate(db)  # votes, answers, rate",
        "thumbs(db)  # topic, downs, votes",
        "by_topic(db)  # topic, answers, flagged, rate",
        "by_topic(db, 'prompt_version', \"topic = 'returns'\")",
        "votes_on_flagged(db, 'returns')  # flagged, voted",
        "flagged_questions(db, 'help-v3')",
        "trace(db, 'wk-00942')",
    ],
    "eval3": [
        "import add_cases",
        "from eval import run",
        "run('cases.jsonl')       # Part 5's ten cases",
        "run('cases_ep17.jsonl')  # ten + two new",
    ],
    "eval4": [
        "from eval import run",
        "run('cases_ep17.jsonl')  # helper now on help-v4",
    ],
}
con = code.InteractiveConsole()
more = False
for line in LINES[sys.argv[1]]:
    print(("... " if more else ">>> ") + line)
    more = con.push(line)
