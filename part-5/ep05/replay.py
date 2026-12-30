"""Replay each scene's REPL lines through code.InteractiveConsole and print what Python shows."""
import code, io, contextlib
SCENES = {
 "cases": ['import json',
  'cases = [json.loads(line)\n         for line in open("cases.jsonl")]',
  'len(cases)', 'cases[1]["question"]', 'cases[1]["must_include"]'],
 "replies": ['replies = json.load(open("replies_v1.json"))', 'replies["c05"]', 'replies["_note"]'],
 "inop": ['"30 days" in "within 30 days of delivery"', '"30 days" in "within a month"', '"30 days" in "within 30 Days"'],
 "passes": ['def passes(case, reply):\n    return case["must_include"] in reply\n',
   'passes(cases[0], replies["c01"])', 'passes(cases[1], replies["c02"])'],
 "rate": ['failed = [c["id"] for c in cases\n          if not passes(c, replies[c["id"]])]',
   'passed = len(cases) - len(failed)', 'passed, len(cases)', 'print(f"pass rate: {passed}/{len(cases)}"\n      f" = {passed / len(cases):.0%}")'],
 "failed": ['print("failed:", failed)', 'replies["c05"]', 'replies["c10"]'],
 "limits": ['ok = "Sorry, ebooks can\'t be returned."', 'passes(cases[1], ok)',
   'bad = "Ebooks cannot be returned? Not true!"', 'passes(cases[1], bad)'],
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
