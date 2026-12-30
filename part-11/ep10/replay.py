"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows. Lines joined with \\n are one multi-line entry."""
import code, io, sys, contextlib, os, pathlib
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE)); os.chdir(HERE)
SCENES = {
 "traits": ["from rmf10 import *",
            "for t in RMF['traits']:\n    print(t)"],
 "functions": ["count()",
               "sum(count().values())"],
 "genai": ["len(RMF['genai_risks'])",
           "RMF['genai_risks'][:2]",
           "len(RMF['genai_profile_subcategories'])"],
 "config": ["rows = load('register.yaml'); len(rows)",
            "problems(dict(rows[2], sub='MEASURE 2.14'))",
            "problems(dict(rows[2], function='MAP'))",
            "problems(dict(rows[2], nist='Hacking'))"],
 "table": ["table(rows[:9])"],
 "evidence": ["evidence(rows)",
              "write_md(rows)",
              "[r['id'] for r in rows if not r['test']]"],
 "coverage": ["coverage(rows)",
              "len(SUBS) - len(covered(rows))"],
 "target": ["want = target(); len(want)",
            "for s in gaps(rows, want):\n    print(s)"],
 "next": ["n = next_actions(rows)",
          "n"],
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
