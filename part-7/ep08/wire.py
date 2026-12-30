"""Start shop_server.py as a subprocess and talk to it over stdio
with raw JSON-RPC lines (protocol 2026-07-28), printing every message."""
import json, subprocess, sys
srv = subprocess.Popen([sys.executable, "-I", "shop_server.py"],
                       stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
META = {"io.modelcontextprotocol/protocolVersion": "2026-07-28",
        "io.modelcontextprotocol/clientInfo": {"name": "helper", "version": "0.1"},
        "io.modelcontextprotocol/clientCapabilities": {}}
def send(id, method, **params):
    line = json.dumps({"jsonrpc": "2.0", "id": id, "method": method,
                       "params": {**params, "_meta": META}})
    srv.stdin.write(line + "\n"); srv.stdin.flush()   # one message per line
    reply = srv.stdout.readline()
    print("-->", line); print("<--", reply.strip()); print()
    return json.loads(reply)
send(1, "server/discover")
send(2, "tools/list")
send(3, "tools/call", name="get_order", arguments={"order_id": "BK-1005"})
send(4, "tools/call", name="get_order", arguments={"order_id": "BK-9999"})
send(5, "resources/templates/list")
send(6, "resources/read", uri="help://returns-books")
send(7, "prompts/list")
send(8, "prompts/get", name="damaged_reply", arguments={"order_id": "BK-1005"})
send(9, "no/such_method")
srv.stdin.close()        # closing stdin is the polite way to stop it
print("exit code", srv.wait())
