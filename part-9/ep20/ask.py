"""Send one message to the local router endpoint and print the status and body."""
import http.client, json, sys
c = http.client.HTTPConnection("127.0.0.1", int(sys.argv[2]) if len(sys.argv) > 2 else 8720)
c.request("POST", "/route", json.dumps({"text": sys.argv[1]}), {"Content-Type": "application/json"})
r = c.getresponse(); print(r.status, r.read().decode())
