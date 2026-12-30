"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows. Lines joined with \\n are one multi-line entry."""
import code, io, sys, contextlib, os, pathlib
PROJECT = pathlib.Path(__file__).resolve().parent.parent / "project1"
sys.path.insert(0, str(PROJECT)); os.chdir(PROJECT)
SCENES = {
 "problem": ["from support import *",
             "pages = load_pages()",
             "pub = public_pages()",
             "len(pages), len(pub)",
             "[p['id'] for p in pages if p not in pub]"],
 "metrics": ["for k, v in targets().items():\n    print(k, v)"],
 "evalset": ["from collections import Counter",
             "rows = load_evalset(); len(rows)",
             "Counter(r['kind'] for r in rows)",
             "len({r['source'] for r in rows if r['source']})"],
 "verify": ["verify(rows)",
            "bad = dict(rows[21], answer='14 days')",
            "verify([bad])['problems']"],
 "risks": ["linked(load_risks())"],
 "tokens": ["page_tokens()",
            "page_tokens('minilm')"],
 "budget": ["b = budget([r['q'] for r in rows])",
            "b"],
 "skeleton": ["tree()"],
 "baseline": ["ask('What does error BK-1042 mean?')",
              "ask('Do you sell audiobooks?')['reply']"],
 "score": ["res = run(ask, rows)",
           "report(score(res))",
           "[r['id'] for r in res[24:] if r['cite']]"],
}
con = code.InteractiveConsole({})
for name in sys.argv[1:] or SCENES:
    print("=====", name)
    for entry in SCENES[name]:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            for ln in entry.split("\n"):
                con.push(ln)
            if "\n" in entry:
                con.push("")
        print(">>> " + entry.replace("\n", "\n... "))
        sys.stdout.write(buf.getvalue())
