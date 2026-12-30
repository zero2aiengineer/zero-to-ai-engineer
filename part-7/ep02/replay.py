"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows."""
import code, io, sys, contextlib
sys.path.insert(0, ".")

SCENES = {
 "fixed-miss": ['from helper import *',
                'q2 = "My order BK-1003 hasn\'t arrived. Can I buy another copy?"',
                'print(workflow(q2))',
                'TRACE'],
 "agent-hit": ['print(agent(q2))', 'TRACE', 'steps()'],
 "wf-code": ['q1 = "Where is my order BK-1003?"',
             'print(workflow(q1))', 'TRACE', 'steps()'],
 "ag-code": ['print(agent(q1))', 'TRACE', 'steps()', '_ = agent(q1)', 'steps()'],
 "trace": ['_ = agent(q2)', 'for h in HIST: print(h)\n'],
 "no-id": ['q3 = "Is Bread Every Day in stock?"',
           'workflow(q3)',
           'print(agent(q3))', 'TRACE'],
 "count": ['for q in (q1, q2, q3):\n    _ = agent(q); print(steps())\n'],
 "guard": ['print(agent(q2, max_steps=2))', 'steps()'],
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
