"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows."""
import code, io, sys, contextlib
sys.path.insert(0, ".")

SCENES = {
 "ask": ['from helper import *',
         'q = "Is the book in my order BK-1003 in stock?"'],
 "act-miss": ['print(act_only(q))', 'print(LOG[2])', 'counts()',
              'for line in LOG: print(line)\n'],
 "cot-miss": ['print(reason_only(q))', 'counts()',
              'check_stock("Maps of the Sea")["in_stock"]',
              'for line in LOG: print(line)\n'],
 "thought": ['_ = react(q)', 'print(LOG[0])', 'print(LOG[1])'],
 "action": ['ACTION.search(LOG[1]).groups()'],
 "observe": ['obs = run("get_order", "BK-1003")',
             'json.loads(obs)["status"]',
             'json.loads(obs)["items"][0]["title"]'],
 "loop": ['print(react(q))', 'counts()'],
 "trace": ['for line in LOG: print(line)\n'],
 "act-only": ['_ = act_only(q)', '"Thought" in " ".join(LOG)',
              '_ = react(q)', '"Thought" in " ".join(LOG)'],
 "cot-only": ['_ = reason_only(q)', 'CALLS', 'print(LOG[1])'],
}

con = code.InteractiveConsole({})
for name, lines in SCENES.items():
    print("=====", name)
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            for l in line.split("\n"):
                con.push(l)
        print(">>> " + line)
        sys.stdout.write(buf.getvalue())
