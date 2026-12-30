"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows."""
import code, io, sys, contextlib
sys.path.insert(0, ".")

SCENES = {
 "slow": ['from par import *',
          'out, secs = timed(one_by_one, ALEX)', 'secs', 'TRACE',
          'print(combine(out)["send"])  # example replies'],
 "wobble": ['[ask(RUI) for _ in range(3)]  # example replies'],
 "sections": ['s = sections(ALEX)', 'list(s)', 's["stock"]',
              'print(s["returns"])'],
 "gather": ['reset()', 'out, secs = timed(at_once, ALEX)', 'secs',
            'TRACE', 'timed(one_by_one, ALEX)[1]'],
 "combine": ['combine(out)["send"][:40]',
             'nosy, secs = timed(at_once, NOSY)', 'nosy["screen"]',
             'combine(nosy)'],
 "samples": ['answer("The book was harmed on the way. Answer: damaged")',
             'print(answer("Probably damaged."))',
             'votes = asyncio.run(samples(RUI))', 'votes'],
 "vote": ['Counter(votes)', 'vote(votes)'],
 "threshold": ['jo = asyncio.run(samples(JO))', 'jo', 'Counter(jo)',
               'vote(jo)'],
 "cost": ['spend(1)',
          'i, o = spend(5)', 'i, o',
          'round(i / 1e6 * 1.80 + o / 1e6 * 9.00, 6)  # made-up prices',
          'timed(samples, RUI)[1]'],
}

con = code.InteractiveConsole({})
for name, lines in SCENES.items():
    print("=====", name)
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            for l in line.split("\n"):
                con.push(l)
            if "\n" in line:
                con.push("")
        print(">>> " + line)
        sys.stdout.write(buf.getvalue())
