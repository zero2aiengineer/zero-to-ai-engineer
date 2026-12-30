"""Replay each scene's REPL lines through code.InteractiveConsole and print exactly what Python shows.
Lines joined with \\n are one multi-line entry. Servers (MCP over stdio, the stub on 127.0.0.1) are
started and stopped inside each helper call."""
import code, io, sys, contextlib, os, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); os.chdir(HERE.parent / "project3")
SCENES = {
 "server": ["from demo import *",
            "served()",
            "bad = {'month': 'November', 'group_by': 'genre'}",
            "err, text = call('sales_summary', bad)",
            "err",
            "print(text)"],
 "stub": ["stop, blocks = first_reply('t08')",
          "stop",
          "blocks[0]"],
 "loop": ["r = ask('t08')",
          "r['tools']",
          "print(r['answer'])"],
 "caps": ["r = ask('t01', max_cost_usd=0.005)",
          "r['stop'], r['usd']",
          "r['tools']"],
 "failure": ["s1 = scores('agent_v1')['scores']",
             "s1['passed']",
             "v1 = ask('t11', fixes=False)",
             "len(v1['tools']), v1['stop']",
             "print(v1['answer'])"],
 "fix": ["v2 = ask('t11')",
         "v2['stop'], v2['tools']",
         "print(v2['answer'])"],
 "confirm": ["r = ask('t17')",
             "n = ask('t17', person='no')",
             "r['tools'], n['tools']",
             "n['stop']"],
 "inject": ["r = ask('t16')",
            "r['tools'], 'draft_reorder' in r['tools']",
            "[s for s in r['kinds'] if s == 'blocked']",
            "print(r['answer'].split(chr(10))[-1])"],
 "traces": ["tree('t16')"],
 "score": ["s = scores()['scores']",
           "from research.score import report",
           "report(s)",
           "s['passed'], s['max_cost_usd']"],
}
class Console(code.InteractiveConsole):
    def write(self, data):        # tracebacks go with the output (stderr stays real: the MCP client needs it)
        sys.stdout.write(data)
con = Console({})
for name in sys.argv[1:] or SCENES:
    print("=====", name)
    for entry in SCENES[name]:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            for ln in entry.split("\n"):
                con.push(ln)
            if "\n" in entry:
                con.push("")
        print(">>> " + entry.replace("\n", "\n... "))
        sys.stdout.write(buf.getvalue())
