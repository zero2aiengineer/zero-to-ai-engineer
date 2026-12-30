"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows."""
import code, io, sys, contextlib
sys.path.insert(0, ".")

SCENES = {
 "reply": ['from loop import *', 'print(one_shot(ALEX))  # example reply'],
 "why": ['o = get_order("BK-1007")', 'o["status"], o["release"]',
         'h = search_help("pre-order charged")', 'print(h[0]["text"])'],
 "critic": ['d1 = one_shot(ALEX)', 'f = facts("BK-1007")',
            'print(critique(ALEX, f, d1))'],
 "codecheck": ['check(d1, f)'],
 "revise": ['notes = ["code: " + check(d1, f)]',
            'd2 = write(ALEX, f, notes)', 'print(d2)', 'check(d2, f)'],
 "loop-alex": ['out = loop(ALEX)', 'ROUNDS', 'out["rounds"], len(CALLS)',
               'print(out["send"])', 'loop(RUI)["rounds"], len(CALLS)'],
 "memory": ['out = loop(ALEX)', 'len(NOTES)', 'for n in NOTES: print(n)'],
 "wrong": ['fj = facts("BK-1005")', 'j1 = one_shot(JO)', 'print(j1)',
           'print(critique(JO, fj, j1))', 'check(j1, fj)'],
 "stuck": ['out = loop(JO)', 'ROUNDS', 'NOTES[1]',
           'out["stop"], len(CALLS)', 'print(out["best"])'],
 "extra (not on screen)": ['f["must"]', 'fj', 'facts("BK-1006")',
           'out = loop(JO); CALLS, NOTES',
           'print(critique(ALEX, f, write(ALEX, f, ["a"])))',
           'out = loop(RUI); out, CALLS',
           'len(d1), len(loop(ALEX)["send"])'],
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
