"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows (Agents #24)."""
import code, io, sys, contextlib, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))

SCENES = {
 "ask": ['from research import *',
         '[(o["id"], o["status"], o["country"])\n for o in list_open_orders()]'],
 "tools": ['[n for n in RISK if risk(n) == "read"]',
           'risk("add_staff_task"), risk("delete_order")'],
 "plan": ['SCRIPT[:] = ["yes"]       # simulated person',
          'r = agent(MAIN)',
          'print(r["plan"])          # example reply',
          'r["calls"][:4]'],
 "cite": ['sorted(cited("[BK-1003], see [help:refunds]"))',
          'r["calls"][6:]'],
 "answer": ['print(r["answer"])        # example reply',
            'sorted(cited(r["answer"]) - r["seen"])'],
 "budget": ['r["steps"], r["tokens"]   # example tokens',
            'print(agent(MAIN, max_steps=3)["answer"])'],
 "pause": ['TASKS'],
 "results": ['from evals import evaluate',
             'rows = evaluate()',
             'for q, c, run in rows:\n    ok = "PASS" if all(c.values()) else "FAIL"\n    print(ok, q[:40])',
             'sum(sum(c.values()) for q, c, run in rows)'],
 "fix": ['[k for k, v in rows[2][1].items() if not v]',
         'print(rows[2][2]["answer"])  # example reply',
         'search_help("pre-order charged")[0]["text"]'],
}

con = code.InteractiveConsole({})
for name, lines in SCENES.items():
    print("=====", name)
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            for l in line.split("\n"):
                con.push(l)
            if "\n" in line or line.startswith("for "):
                con.push("")
        print(">>> " + line)
        sys.stdout.write(buf.getvalue())
