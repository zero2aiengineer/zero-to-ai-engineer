"""Replay each scene's REPL lines through code.InteractiveConsole and print what Python shows."""
import code, io, contextlib
SCENES = {
 "relevant": ['import json', 'rel = json.load(open("relevant.json"))', 'rel["c05"]', 'rel["c10"]'],
 "topk": ['top = json.load(open("retrieved.json"))', 'top["c01"]', 'top["c05"]'],
 "recall": ['def recall_at_k(top, relevant, k):\n    hits = len(set(top[:k]) & set(relevant))\n    return hits / len(relevant)',
   'recall_at_k(top["c04"], rel["c04"], 1)', 'recall_at_k(top["c04"], rel["c04"], 2)', 'top["c04"]'],
 "verdicts": ['d = json.load(open("claims.json"))', 'd["c02"][0]', 'd["c07"][1]'],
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
