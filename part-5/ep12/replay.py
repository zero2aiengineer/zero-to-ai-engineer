"""Replay each scene's REPL lines through code.InteractiveConsole and
print exactly what Python shows. Needs the stub running (see run.sh)."""
import code, io, contextlib
SCENES = {
 "setup": ['import json',
  'from check import passes',
  'cases = [json.loads(l) for l in open("cases.jsonl")]'],
 "slip": ['R = json.load(open("replies_ep12.json"))',
  'R["c02"]', 'passes(cases[1], R["c02"])',
  'R["c07"]', 'passes(cases[6], R["c07"])'],
 "count": ['code = [passes(c, R[c["id"]]) for c in cases]',
  'sum(code), len(code)', 'R["c03"]', 'cases[2]["must_include"]'],
 "verdict": ['V12 = json.load(open("verdicts_ep12.json"))',
  'print(V12["c07"])'],
 "parse": ['from judge import parse',
  'parse(V12["c07"])', 'parse("<verdict> PASS </verdict>")',
  'print(parse("Verdict: pass"))'],
 "call": ['from judge import judge',
  'text = judge(cases[6], R["c07"])', 'parse(text)'],
 "rate": ['def grade(c): return parse(judge(c, R[c["id"]]))\n',
  'v = [grade(c) for c in cases]',
  'v.count("PASS"), v.count("FAIL"), v.count(None)',
  'v.count("PASS") / len(v)'],
 "compare": ['ids = [c["id"] for c in cases]',
  'ok = [x == "PASS" for x in v]',
  '[i for i, a, b in zip(ids, code, ok) if a != b]'],
}
con = code.InteractiveConsole()
for name, lines in SCENES.items():
    print(f"## {name}")
    for src in lines:
        for i, l in enumerate(src.split("\n")):
            if l or i == 0:
                print((">>> " if i == 0 else "... ") + l)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            more = False
            for l in src.split("\n"):
                more = con.push(l)
            if more: con.push("")
        print(buf.getvalue(), end="")
