"""Replay each scene's REPL lines through code.InteractiveConsole and print what Python shows."""
import code, io, contextlib
SCENES = {
 "agree": ['import json', 'd = json.load(open("labels_r1.json"))', 'rows = d["items"]',
   'a = [r["a"] for r in rows]', 'b = [r["b"] for r in rows]',
   'sum(x == y for x, y in zip(a, b)) / len(rows)'],
 "coin": ['lazy = ["P"] * 40', 'sum(x == y for x, y in zip(a, lazy)) / 40'],
 "sample": ['len(rows), a.count("P"), b.count("P")', 'rows[30]["reply"]', 'rows[30]["a"], rows[30]["b"]'],
 "raw": ['from sklearn.metrics import confusion_matrix', 'confusion_matrix(a, b, labels=["P", "F"])'],
 "chance": ['pa = a.count("P") / 40', 'pb = b.count("P") / 40', 'pe = pa * pb + (1 - pa) * (1 - pb)', 'round(pe, 3)'],
 "kappa": ['from sklearn.metrics import cohen_kappa_score', 'round(cohen_kappa_score(a, b), 2)',
   'cohen_kappa_score(a, lazy)'],
 "byhand": ['po = 34 / 40', 'round((po - pe) / (1 - pe), 2)', 'round(pe, 3), round(1 - pe, 3)'],
 "disagree": ['bad = [r for r in rows if r["a"] != r["b"]]', '[r["id"] for r in bad]',
   'bad[0]["reply"]', 'bad[5]["reply"]'],
}
con = code.InteractiveConsole()
for name, lines in SCENES.items():
    print(f"## {name}")
    for src in lines:
        for i, l in enumerate(src.split("\n")):
            print((">>> " if i == 0 else "... ") + l)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            more = False
            for l in src.split("\n"):
                more = con.push(l)
            if more: con.push("")
        print(buf.getvalue(), end="")
