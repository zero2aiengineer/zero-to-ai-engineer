"""Same server, spoken to the older way (protocol 2025-11-25):
initialize, then notifications/initialized, then tools/list."""
import json, subprocess, sys
srv = subprocess.Popen([sys.executable, "-I", "shop_server.py"],
                       stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
def put(msg):
    line = json.dumps(msg); print("-->", line)
    srv.stdin.write(line + "\n"); srv.stdin.flush()
def get():
    raw = srv.stdout.readline(); print("<--", raw.strip()); print()
put({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
     "protocolVersion": "2025-11-25", "capabilities": {},
     "clientInfo": {"name": "helper", "version": "0.1"}}}); get()
put({"jsonrpc": "2.0", "method": "notifications/initialized"}); print()
put({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}); get()
srv.stdin.close(); print("exit code", srv.wait())
