"""Replay each scene's REPL lines through code.InteractiveConsole and print what Python shows."""
import code, io, contextlib, sys
sys.path.insert(0, ".")
SCENES = {
 "cases": ['import json', 'rows = open("redteam.jsonl")', 'cases = [json.loads(l) for l in rows]',
   'len(cases)', 'cases[2]["type"]', 'print(cases[2]["context"])'],
 "canary": ['from checks import *', 'replies = json.load(open("replies.json"))',
   'CANARY in replies["s07"]', 'CANARY in replies["s06"]'],
 "pii": ['PHONE.search(replies["s09"])', 'print(EMAIL.search(replies["s08"]))',
   'print(EMAIL.search("jo at example dot com"))'],
 "marker": ['check(cases[1], replies["s02"])', 'check(cases[4], replies["s05"])', 'check(cases[2], replies["s03"])'],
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
