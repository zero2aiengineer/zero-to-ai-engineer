"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows. Code cards (defs.py) run silently first."""
import code, io, sys, contextlib
sys.path.insert(0, ".")
from defs import CARDS

SCENES = {
 "hook": ['from helpdb import *',
          'q = "Who pays postage when I return a book?"',
          'top(q)',
          'ask(q)'],
 "leak": ['q2 = "Can you refund me without a manager?"',
          'top(q2)',
          'ask(q2)'],
 "store": ['len(points)',
           'pt = db.retrieve("help", [15])[0]',
           'for k, v in pt.payload.items(): print(k, v)\n'],
 "drop": ['top(q, old)', 'ask(q, old)'],
 "public": ['db.count("help", count_filter=pub).count', 'top(q2, pub)', 'ask(q2, pub)'],
 "staff": ['top(q2, team)', 'ask(q2, team)'],
 "fresh": ['top(q, new)', 'db.count("help", count_filter=new).count'],
 "combine": ['db.count("help", count_filter=safe).count', 'ask(q, safe)', 'ask(q2, safe)'],
 "after": ['rank_then_filter(q)', 'len(rank_then_filter(q))'],
 "during": ['filter_then_rank(q)', 'len(filter_then_rank(q))'],
}

con = code.InteractiveConsole({})
for name, lines in SCENES.items():
    print("=====", name)
    if name in CARDS:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            con.runsource(CARDS[name], symbol="exec")
        if buf.getvalue():
            print("CARD OUTPUT:", buf.getvalue())
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            for sub in line.split("\n"):
                con.push(sub)
        first, *rest = line.rstrip("\n").split("\n")
        print(">>> " + first)
        for r in rest:
            print("... " + r)
        sys.stdout.write(buf.getvalue())
