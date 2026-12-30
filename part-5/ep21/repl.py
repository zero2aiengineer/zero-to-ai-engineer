# Replays the REPL lines shown on screen through Python's own console, with real output.
# agent_eval.py is loaded silently first (RUNS, outcome, tool_ok, steps_ok, first_fail, pass_hat_k).
import code, runpy, sys
sys.path.insert(0, ".")
BASE = runpy.run_path("agent_eval.py")
BASE["Counter"] = __import__("collections").Counter
SESSIONS = {
"final-only": ['r2 = RUNS[1]', 'text = r2["steps"][-1]["reply"]', '"5 working days" in text'],
"trace": ['steps = RUNS[1]["steps"]', 'len(steps)', 'steps[2]["tool"]', 'steps[2]["args"]'],
"outcome": ['final_state(RUNS[1])', '[outcome(r) for r in RUNS[:4]]'],
"tool-calls": ['bad = RUNS[3]["steps"][0]', 'bad["args"], tool_ok(bad)', '[tools_ok(r) for r in RUNS[:4]]'],
"steps": ['[steps_ok(r) for r in RUNS[:4]]', 'r3 = RUNS[2]', 'outcome(r3), steps_ok(r3)'],
"where-fails": ['first_fail(RUNS[3])', 'first_fail(RUNS[2])', 'first_fail(RUNS[1])', 'print(first_fail(RUNS[0]))'],
"group-fails": ['fs = [first_fail(r) for r in RUNS]', 'top = Counter(f[1] for f in fs if f)', 'top.most_common(1)'],
"pass-k": ['n, c = len(RUNS), sum(map(outcome, RUNS))', 'n, c', 'for k in (1, 2, 4, 8):',
           '    print(k, round(pass_hat_k(n, c, k), 3))', ''],
"pipeline": ['ok = {"extract": True, "look_up": False,', '      "reply": False}',
             'next(k for k, v in ok.items() if not v)'],
}
for name, lines in SESSIONS.items():
    print(f"## {name}")
    con = code.InteractiveConsole(locals=dict(BASE))
    more = False
    for line in lines:
        print("..." if more else ">>>", line)
        more = con.push(line)
    print()
