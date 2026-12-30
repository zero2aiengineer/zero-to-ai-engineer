"""Speak MCP to the server by hand: JSON-RPC 2.0, one message per line, over stdio."""
import json, subprocess, sys
p = subprocess.Popen([sys.executable, "-I", "shop_server.py"], stdin=subprocess.PIPE,
                     stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
META = {"io.modelcontextprotocol/protocolVersion": "2026-07-28",
        "io.modelcontextprotocol/clientCapabilities": {},
        "io.modelcontextprotocol/clientInfo": {"name": "by-hand", "version": "0.1"}}
def ask(i, method, **params):
    line = json.dumps({"jsonrpc": "2.0", "id": i, "method": method, "params": {**params, "_meta": META}})
    p.stdin.write(line + "\n"); p.stdin.flush()
    return json.loads(p.stdout.readline())
r = ask(1, "server/discover"); print(json.dumps(r)[:500])
r = ask(2, "tools/list"); print([t["name"] for t in r["result"]["tools"]])
r = ask(3, "tools/call", name="check_stock", arguments={"title": "bread"})
print(json.dumps(r))
p.stdin.close(); p.wait()
