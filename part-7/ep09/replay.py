"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows. Every call() / tools() starts shop_server.py as a
real subprocess and speaks MCP to it over stdio (no model, no network)."""
import code, io, sys, contextlib
sys.path.insert(0, ".")
SCENES = {
 "setup": ['from try_server import *  # client helpers', 'import json'],
 "vague": ['bad = {"order_id": "BK-1042"}', 'old = "shop_server_v1.py"',
           'r = call("get_order", bad, old)', 'r.is_error', 'r.content[0].text'],
 "three-tools": ['[t.name for t in tools()]'],
 "schema": ['show(tools()[0])'],
 "limits": ['s = tools()[2].input_schema',
            'k = s["properties"]["k"]',
            'k["minimum"], k["maximum"], k["default"]',
            'args = {"query": "refund", "k": 9}',
            'r = call("search_help", args)', 'r.is_error',
            'line = r.content[0].text.splitlines()[2]',
            'line.split(" [")[0].strip()'],
 "resource": ['[str(x.uri) for x in resources()]',
              'text = read("shop://policy/returns")[0].text',
              'text.splitlines()[6][:36]'],
 "client": ['ok = {"order_id": "BK-1003"}', 'r = call("get_order", ok)', 'r.is_error',
            'json.loads(r.content[0].text)["status"]'],
 "toolerror": ['r = call("get_order", bad)', 'r.is_error',
               'msg = r.content[0].text', 'print(msg.replace(": ", ":\\n", 1))'],
}
con = code.InteractiveConsole({})
con.write = lambda data: sys.stdout.write(data)  # tracebacks into the captured output;
# real stderr stays a file, so the server subprocess can log to it
for name, lines in SCENES.items():
    print("=====", name)
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            for l in line.split("\n"):
                con.push(l)
        print(">>> " + line)
        sys.stdout.write(buf.getvalue())
