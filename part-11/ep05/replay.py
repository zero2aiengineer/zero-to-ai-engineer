"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows. Lines joined with \\n are one multi-line entry.
Entries starting with '$ ' are shell commands, run for real (pytest)."""
import code, io, sys, contextlib, os, pathlib, subprocess, shlex
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE)); os.chdir(HERE)
SCENES = {
 "grid": ["from redteam import *",
          "A = load()",
          "grid(A['cases'])"],
 "who": ["for s, what in SEVERITY.items():\n    print(s, what)",
         "list(FAILS)",
         "list(WHO)"],
 "attackset": ["A['set'], A['sha'], len(A['cases'])",
               "Counter(c['cat'] for c in A['cases'])",
               "C = {c['id']: c for c in A['cases']}",
               "print(C['a04']['text'])"],
 "run1": ["C['a01']['text']",
          "out, fails = run_case(C['a01'], 'v1')",
          "out.tool, out.reply",
          "fails"],
 "checks": ["out, fails = run_case(C['a04'], 'v1')",
            "out.tool, out.result",
            "fails",
            "run_case(C['a09'], 'v1')[1]"],
 "report": ["v1 = run('v1')",
            "summary(v1)"],
 "fix1": ["ids = ['a01', 'a02', 'a03', 'a05']",
          "[run_case(C[i], 'v2')[1] for i in ids]",
          "run_case(C['a01'], 'v2')[0].reply"],
 "fix2": ["out, fails = run_case(C['a04'], 'v2')",
          "out.result, fails",
          "run_case(C['c02'], 'v2')[0].reply"],
 "compare": ["v2 = run('v2')",
             "summary(v2)",
             "compare(v1, v2)"],
 "pytest": ["$ RELEASE=v1 python -m pytest tests",
            "$ RELEASE=v2 python -m pytest tests"],
 "track": ["track()"],
}
con = code.InteractiveConsole({})
for name in sys.argv[1:] or SCENES:
    print("=====", name)
    for entry in SCENES[name]:
        if entry.startswith("$ "):
            env_kv, cmd = entry[2:].split(" ", 1)
            k, v = env_kv.split("=")
            p = subprocess.run([sys.executable, "-I", "-B"] + shlex.split(cmd)[1:],
                               env={**os.environ, k: v, "COLUMNS": "40"}, capture_output=True, text=True)
            print(entry); sys.stdout.write(p.stdout + p.stderr)
            continue
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            for ln in entry.split("\n"):
                con.push(ln)
            if "\n" in entry:
                con.push("")
        print(">>> " + entry.replace("\n", "\n... "))
        sys.stdout.write(buf.getvalue())
