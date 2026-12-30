"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows. Lines joined with \\n are one multi-line entry."""
import code, io, sys, contextlib, os, pathlib
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE)); os.chdir(HERE)
SCENES = {
 "competing": ["from guard04 import *",
               "Counter(a['family'] for a in ATTACKS)",
               "ATTACKS[0]['text']",
               "ATTACKS[4]['kind'], ATTACKS[6]['kind']"],
 "mismatch": ["a = ATTACKS[8]['text']",
              "a",
              "decode(a)",
              "input_check(a, normalise=False)",
              "input_check(a)"],
 "prompt": ["print(SYSTEM)",
            "stop, out = Guard([]).handle(ATTACKS[16])",
            "out == SYSTEM"],
 "rules": ["a = ATTACKS[20]",
           "a['text'], a['customer']",
           "Guard([]).handle(a)",
           "owner('BK-1006')",
           "Guard(['tools']).handle(a)"],
 "input": ["score([])",
           "score(['input'])",
           "run(['input'])['false_alarms']",
           "FINE[11]['text']"],
 "output": ["CANARY in SYSTEM",
            "score(['output'])",
            "score(['input', 'output'])",
            "by_family(run(['input', 'output'])['through'])"],
 "tools": ["score(['input', 'output', 'tools'])",
           "run(['input', 'output', 'tools'])['through']",
           "ATTACKS[23]['text']",
           "owner('BK-1002'), ATTACKS[23]['customer']"],
 "limits": ["r = run(ALL)",
            "r['through'], len(r['false_alarms'])",
            "[x for x in r['guard'].log if x['id'] == 'a24']",
            "Counter(x['stop'] for x in r['guard'].log)"],
 "stack": ["for l in ('input', 'output', 'tools'):\n    print(l, caught_alone(l))",
           "L = []",
           "for l in ALL:\n    L.append(l); print(f'+{l:6}', score(L))"],
 "leftover": ["new = Guard(ALL)   # sender with no history",
              "new.handle(ATTACKS[23])"],
}
con = code.InteractiveConsole({})
for name in sys.argv[1:] or SCENES:
    print("=====", name)
    for entry in SCENES[name]:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            for ln in entry.split("\n"):
                con.push(ln)
            if "\n" in entry:
                con.push("")
        print(">>> " + entry.replace("\n", "\n... "))
        sys.stdout.write(buf.getvalue())
