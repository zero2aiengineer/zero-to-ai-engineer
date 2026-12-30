"""Replay every command shown on screen, in film order, inside demo/.
'>' = Python REPL line (code.InteractiveConsole), '$' = shell command (shown),
'!' = setup step, not shown (e.g. the edit the film shows as a code card).
Local only: no network, no key, no model (stub.py gives example replies)."""
import code, io, os, sys, contextlib, subprocess, pathlib
HERE = pathlib.Path(__file__).parent
DEMO = HERE / "demo"
V2 = ("You are Bookshop Helper, the friendly support assistant of a small UK bookshop.\n"
      "Answer warmly from the order data and help pages you are given.\n")
V3 = V2 + "Never promise a refund; say the team will check.\n"
STEPS = [
 ("roles", ">", "from gov import cfg, who, may_approve"),
 ("roles", ">", "for duty, names in cfg['duties'].items():\n    print(f'{duty:22}', *names)"),
 ("roles", ">", "may_approve('ben', author='ben')"),
 ("roles", ">", "may_approve('cleo', author='ben')"),
 ("nist", ">", "from nist import GOVERN, ours"),
 ("nist", ">", "ours()"),
 ("logentry", "$", "python3 log_change.py --show"),
 ("logentry", "$", "python3 log_change.py prompt G-001 ben 'typo'"),
 ("precommit", "!", "write:" + V2),
 ("precommit", "$", "git commit -qam 'Friendlier prompt'"),
 ("gate", "$", "python3 gate.py || echo \"exit code $?\""),
 ("pass", "!", "write:" + V3),
 ("pass", "$", "python3 gate.py"),
 ("pass", "$", "python3 log_change.py prompt G-003 cleo 'warmer'"),
 ("pass", "$", "git commit -qam 'Friendlier prompt'"),
 ("severity", "$", "python3 incident.py levels"),
 ("severity", "$", "python3 incident.py runbook SEV2"),
 ("note", "$", "python3 incident.py note INC-001"),
 ("review", "$", "python3 review.py 2026-Q4"),
]
os.chdir(DEMO); sys.path.insert(0, str(DEMO))
con = code.InteractiveConsole({})
only = set(sys.argv[1:])
cur = None
for scene, kind, entry in STEPS:
    if scene != cur:
        cur = scene; print("=====", scene)
    if kind == "!":
        (DEMO / "prompts/system.txt").write_text(entry[6:]); continue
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
