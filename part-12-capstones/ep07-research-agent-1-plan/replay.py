"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows. Lines joined with \\n are one multi-line entry."""
import code, io, sys, contextlib, os, pathlib
PROJECT = pathlib.Path(__file__).resolve().parent.parent / "project3"
sys.path.insert(0, str(PROJECT)); os.chdir(PROJECT)
SCENES = {
 "tasks": ["from research import *",
           "len(catalogue()), len(sales()), len(returns())",
           "len(invoices()), LAST_MONTH",
           "rows = load_evalset()",
           "print(rows[0]['q'])"],
 "tools": ["table()",
           "check_tools()['problems']"],
 "schema": ["bad = {'month': 'November', 'group_by': 'genre'}",
            "validate('sales_summary', bad)",
            "po = {'isbn': '9780000000042', 'copies': 20}",
            "call('draft_reorder', po)"],
 "mcp": ["m = check_mcp()",
         "m['transport'], m['served'], m['not_served']",
         "m['matches_tools_json']"],
 "budgets": ["fixed()",
             "res = run(answer, rows)",
             "budget(rows, res)"],
 "traces": ["t = res[0]['trace']",
            "for s in t.spans[1:]:\n    print(s['tool'], s['result_chars'])"],
 "evalset": ["from collections import Counter",
             "len(rows), Counter(r['expect'] for r in rows)",
             "len({r['type'] for r in rows})"],
 "expected": ["rows[0]['facts']",
              "check_evalset()"],
 "risks": ["scan_docs()",
           "linked()"],
 "baseline": ["q = rows[0]['q']; route(q)",
              "print(answer(q, Trace('t01')))"],
 "score": ["s, g = score(res, rows)",
           "report(s)",
           "[x['id'] for x in g if not ok(x)]"],
}
from research.score import ok  # noqa: E402  (so 'ok' exists in the console below)
con = code.InteractiveConsole({"ok": ok})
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
