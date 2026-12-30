"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows."""
import code, io, sys, contextlib
sys.path.insert(0, ".")

SCENES = {
 "one-agent": ['from multi import *', 'print(TASK)',
               'answer, secs = timed(one_agent)', 'print(answer)',
               'SIZES["one agent"]', 'report()'],
 "lead": ['reset(); answer = lead_agent()',
          'TRACE[0]', 'len(briefs())', 'print(briefs()[0])'],
 "subagent": ['b = briefs()[1]', 'subagent(9, b)',
              'SIZES["sub 9"]'],
 "contexts": ['reset(); answer = lead_agent()', 'report()', 'print(answer)'],
 "parallel": ['reset(); timed(one_agent)[1]',
              'reset(); timed(lead_agent, workers=1)[1]',
              'reset(); timed(lead_agent)[1]'],
 "tokens": ['reset(); _ = one_agent(); a = total()', 'ca = cost()',
            'reset(); _ = lead_agent(); b = total()', 'cb = cost()',
            'a, b, round(b / a, 2)', 'ca, cb   # USD per 1,000 runs, made-up'],
 "handoff": ['reset(); answer = lead_agent(system=LEAD_VAGUE)',
             'briefs()', 'checked()', 'print(answer)', 'total()'],
 "fix": ['reset(); _ = lead_agent()', 'checked()',
         'all(n == 1 for n in checked().values())'],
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
