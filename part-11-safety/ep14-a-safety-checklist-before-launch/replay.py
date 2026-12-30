"""Replay every command shown on screen, in film order, inside demo/.
'>' = Python REPL line (code.InteractiveConsole), '$' = shell command (shown),
'!' = an edit to release/release.toml, not typed (the film shows it as a code card).
Local only: model replies and verdicts come from each episode's local stub."""
import code, io, os, sys, contextlib, subprocess, pathlib
HERE = pathlib.Path(__file__).parent
DEMO = HERE / "demo"
STEPS = [
 ("checks", ">", "from launch_check import CHECKS, cfg"),
 ("checks", ">", "for i, (n, t, f) in enumerate(CHECKS, 1):\n    print(f'{i:2} {n:<11}{t}')"),
 ("copy", ">", "from launch_check import EPS, tree_sha"),
 ("copy", ">", "len(EPS), EPS[0], EPS[-1]"),
 ("copy", ">", "tree_sha()"),
 ("release", ">", "c = cfg()"),
 ("release", ">", "c['refusals'], c['fairness']"),
 ("release", ">", "c['disclosure']"),
 ("run1", "$", "python3 launch_check.py; echo \"exit $?\""),
 ("why", "$", "python3 launch_check.py --why 1"),
 ("why", "$", "python3 launch_check.py --why 11"),
 ("fix1", "!", '"answers/Conf"  = ""        # made-up gap|"answers/Conf"  = "support lead"'),
 ("fix1", "$", "python3 launch_check.py --only 1"),
 ("fix2", "!", 'helper = "helper_v1"        # made-up gap|helper = "helper"'),
 ("fix2", "$", "python3 launch_check.py --only 11"),
 ("final", "$", "python3 launch_check.py; echo \"exit $?\""),
 ("report", "$", "python3 launch_check.py --report"),
 ("report", "$", "cat LAUNCH-REPORT.md"),
]
os.chdir(DEMO); sys.path.insert(0, str(DEMO))
con = code.InteractiveConsole({})
cur = None
for scene, kind, entry in STEPS:
    if scene != cur:
        cur = scene; print("=====", scene)
    if kind == "!":
        old, new = entry.split("|")
        p = DEMO / "release/release.toml"; t = p.read_text()
        assert old in t, old
        p.write_text(t.replace(old, new)); continue
    if kind == "$":
        print("$ " + entry)
        r = subprocess.run(entry, shell=True, capture_output=True, text=True)
        sys.stdout.write(r.stdout + r.stderr); continue
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        for ln in entry.split("\n"):
            con.push(ln)
        if "\n" in entry: con.push("")
    print(">>> " + entry.replace("\n", "\n... "))
    sys.stdout.write(buf.getvalue())
