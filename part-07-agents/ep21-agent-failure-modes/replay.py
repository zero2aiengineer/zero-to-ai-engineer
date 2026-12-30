"""Replay each scene's REPL lines through code.InteractiveConsole and
print exactly what Python shows."""
import code, io, sys, contextlib
sys.path.insert(0, ".")

SCENES = {
 "done": ['from failures import *',
          'c = CASES["false-done"]; c["q"]',
          't = run("false-done")',
          'print(t["answer"])',
          'used(t)'],
 "quiet": ['list(CASES)',
           '[f.__name__ for f in CHECKS]'],
 "trace": ['c = CASES["good"]; t = run("good")',
           'show(t)',
           'check(t, c)'],
 "loop": ['c = CASES["loop"]; t = run("loop")',
          'len(t["steps"]), t["stop"]',
          '{s["input"]["query"] for s in t["steps"]}',
          'loop(t, c)'],
 "wrong-tool": ['c = CASES["wrong-tool"]; t = run("wrong-tool")',
                'show(t)',
                'wrong_tool(t, c)'],
 "made-up": ['c = CASES["made-up"]; t = run("made-up")',
             'show(t)',
             'made_up(t, c)',
             't["steps"][0]["out"]["customer"]'],
 "tool-error": ['c = CASES["tool-error"]; t = run("tool-error")',
                'show(t)',
                'ignored_error(t, c)',
                't["steps"][0]["out"]'],
 "give-up": ['c = CASES["give-up"]; c["q"]',
             't = run("give-up"); show(t)',
             'gave_up(t, c)'],
 "false-done": ['c = CASES["false-done"]; t = run("false-done")',
                'false_done(t, c)',
                'cancel_order("BK-1004")'],
 "overreach": ['c = CASES["overreach"]; t = run("overreach")',
               'used(t)',
               'print(t["answer"])',
               'overreach(t, c)',
               'show(t)'],
 "suite": ['rows = suite()'],
 "limits": ['c = CASES["tool-error"]; t = run("tool-error")',
            'a = "Sorry for the wait! On its way."',
            'print(ignored_error({**t, "answer": a}, c))'],
 "passk": ['R = [trials(n) for n in FLAKY]',
           '[sum(r) for r in R]',
           '[round(pass_hat_k(R, k), 2) for k in (1,2,4,8)]'],
 "extra (not on screen)": ['for n in CASES: print(n, check(run(n), CASES[n]))',
           'R', 'pass_hat_k([[True]*7 + [False]], 2)',
           'CASES["made-up"]["q"], CASES["wrong-tool"]["q"], CASES["tool-error"]["q"], CASES["overreach"]["q"]',
           'CASES["false-done"]'],
}

con = code.InteractiveConsole({})
for name, lines in SCENES.items():
    print("=====", name)
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            for l in line.split("\n"):
                con.push(l)
            if line.startswith("for "):
                con.push("")
        print(">>> " + line)
        sys.stdout.write(buf.getvalue())
