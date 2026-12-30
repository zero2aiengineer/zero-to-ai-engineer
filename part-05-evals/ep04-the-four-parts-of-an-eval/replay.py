"""Replay each scene's REPL lines and print exactly what Python shows."""
import code, io, contextlib
SCENES = {
 "by-hand": ['from bookshop import ask, cases', 'print(ask(cases[1]))'],
 "cases": ['import json', 'cases = [json.loads(line)', '         for line in open("cases.jsonl")]', 'len(cases)', 'cases[1]["question"]'],
 "target": ['cases[1]["must_include"]', 'cases[4]["question"]', 'cases[4]["must_include"]'],
 "system": ['from bookshop import ask', 'print(ask(cases[1]))'],
 "check": ['from bookshop import check', 'check(ask(cases[0]), cases[0])', 'check(ask(cases[1]), cases[1])'],
 "rate": ['results = {c["id"]: check(ask(c), c)', '           for c in cases}', 'passed = sum(results.values())', 'passed, len(results)', 'f"{passed / len(results):.0%}"'],
 "fails": ['[k for k, ok in results.items() if not ok]', 'print(ask(cases[9]))'],
}
con = code.InteractiveConsole({})
for name, lines in SCENES.items():
    print("=====", name)
    more = False
    for l in lines:
        print(("... " if more else ">>> ") + l)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            more = con.push(l)
        print(buf.getvalue(), end="")
