# Replays the REPL lines shown on screen through Python's own console: each input is
# printed after ">>> " (or "... " for a continuation line) with the real output below.
# Setup (running cm.py for truth/flags) happens silently first.
import code, contextlib, io, runpy, sys
sys.path.insert(0, ".")
with contextlib.redirect_stdout(io.StringIO()):
    BASE = runpy.run_path("cm.py")
SESSIONS = {
"flags": ['flags.count("bad")', 'len(flags)'],
"accuracy": ['truth = ["bad"] * 10 + ["ok"] * 190', 'flags = ["ok"] * 200',
             'accuracy_score(truth, flags)', 'recall_score(truth, flags, pos_label="bad")'],
"labels": ['truth[:5]', 'flags[:5]'],
"matrix": ['print(confusion_matrix(truth, flags,', '    labels=["ok", "bad"]))'],
"read": ['m = confusion_matrix(truth, flags, labels=["ok", "bad"])',
         'tn, fp, fn, tp = m.ravel().tolist()', 'tn, fp, fn, tp'],
"alarm": ['replies["r02"]["reply"]', 'labels["r02"], flags[1]'],
"miss": ['replies["r04"]["reply"]', 'labels["r04"], flags[3]'],
"precision": ['5 / (5 + 2)', 'precision_score(truth, flags, pos_label="bad")'],
"recall": ['5 / (5 + 3)', 'recall_score(truth, flags, pos_label="bad")'],
"extremes": ['allbad = ["bad"] * 20', 'recall_score(truth, allbad, pos_label="bad")',
             'precision_score(truth, allbad, pos_label="bad")'],
}
for name, lines in SESSIONS.items():
    print(f"## {name}")
    con = code.InteractiveConsole(locals=dict(BASE))
    more = False
    for line in lines:
        print("..." if more else ">>>", line)
        more = con.push(line)
    print()
