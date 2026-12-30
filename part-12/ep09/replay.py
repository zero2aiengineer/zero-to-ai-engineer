"""Replay each scene's REPL lines through code.InteractiveConsole and print exactly what Python shows."""
import code, io, sys, contextlib, os, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); os.chdir(HERE.parent / "project3")
SCENES = {
 "planner": ["from demo import *",
             "q = 'Which science books are out of stock?'",
             "step(q)",
             "dev()"],
 "holdout": ["s = scores()['scores']",
             "s['passed'], s['tasks']",
             "failed()",
             "s['planner_sha256']"],
 "smol": ["smol()",
          "smol_reply('h06')"],
 "review": ["tree('h07')",
            "review()"],
 "metrics": ["s = scores()['scores']",
             "s['tool_call_accuracy'], s['call_recall']",
             "s['call_precision']",
             "s['usd']",
             "s['steps']",
             "s['ms']"],
 "inject": ["inject('injection_v1')"],
 "fix": ["inject()"],
 "gate1": ["gate_run1()"],
 "gate2": ["gate()"],
}
class Console(code.InteractiveConsole):
    def write(self, data):
        sys.stdout.write(data)
con = Console({})
for name in sys.argv[1:] or SCENES:
    print("=====", name)
    for entry in SCENES[name]:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            for ln in entry.split("\n"):
                con.push(ln)
            if "\n" in entry:
                con.push("")
        print(">>> " + entry.replace("\n", "\n... "))
        sys.stdout.write(buf.getvalue())
