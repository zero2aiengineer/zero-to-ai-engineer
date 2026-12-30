"""Replay each scene's REPL lines through code.InteractiveConsole and print what Python shows."""
import code, io, contextlib
SCENES = {
 "trust": ['import json', 'v = json.load(open("batch.json"))["verdicts"]',
   'len(v), v.count("P") / len(v)'],
 "label": ['lab = json.load(open("labels_200.json"))', 'human, judge = lab["human"], lab["judge"]',
   'len(human), human.count("P"), human.count("F")', 'human[:12]', 'judge[:12]'],
 "table": ['from collections import Counter', 'c = Counter(zip(human, judge))',
   'for k, n in c.most_common(): print(*k, n)\n', '(c["P", "P"] + c["F", "F"]) / 200'],
 "tpr": ['tpr = c["P", "P"] / human.count("P")', 'tpr'],
 "tnr": ['tnr = c["F", "F"] / human.count("F")', 'tnr'],
 "correct": ['def corrected(obs, tpr, tnr):\n    return (obs + tnr - 1) / (tpr + tnr - 1)\n',
   'corrected(0.80, tpr, tnr)', 'round(corrected(0.80, tpr, tnr), 3)'],
 "plugback": ['judged = judge.count("P") / 200', 'judged', 'round(corrected(judged, tpr, tnr), 3)',
   'human.count("P") / 200'],
 "algebra": ['p = 0.65 / 0.75', 'round(0.90 * p + (1 - 0.85) * (1 - p), 10)'],
 "limits": ['round(corrected(0.80, 0.95, 0.60), 3)', 'corrected(0.80, 0.50, 0.50)'],
}
con = code.InteractiveConsole()
for name, lines in SCENES.items():
    print(f"## {name}")
    for src in lines:
        for i, l in enumerate(src.rstrip("\n").split("\n")):
            print((">>> " if i == 0 else "... ") + l)
        if src.endswith("\n"): print("... ")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            more = False
            for l in src.split("\n"):
                more = con.push(l)
            if more: con.push("")
        print(buf.getvalue(), end="")
