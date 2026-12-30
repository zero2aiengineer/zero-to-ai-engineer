"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows."""
import code, io, sys, contextlib
sys.path.insert(0, ".")

SCENES = {
 "ask": ['from orchestra import *',
         'orders_of("C003")',
         'customer("C003")["loyalty_points"]'],
 "why": ['print(RUI["email"])',
         'orders_of("C004")'],
 "plan": ['pl = plan(JO)',
          'for s in pl.subtasks: print(s.target, s.job)',
          'calls()'],
 "rui": ['[s.target for s in plan(RUI).subtasks]', 'calls()'],
 "worker": ['LOG.clear(); TOOLLOG.clear()',
            'print(worker(2, pl.subtasks[1]))  # example reply',
            'TOOLLOG', 'LOG'],
 "run": ['reply = run(JO)', 'calls()', 'sizes()',
         'sum(n for _, _, n in TOOLLOG)',
         'sum(len(f) for f in LAST["found"])'],
 "synth": ['print(reply)  # example reply', 'len(reply)'],
 "sections": ['SECTIONS', 'len(SECTIONS)',
              '[s.target for s in plan(JO).subtasks]',
              '[s.target for s in plan(RUI).subtasks]'],
 "compare": ['reply = run(RUI)', 'calls()', 'sizes()', 'print(reply)  # example reply'],
 "counts (not on screen)": ['r = run(JO); LOG', 'TOOLLOG', 'LAST["found"]',
                            'help_search("standard UK delivery")'],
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
