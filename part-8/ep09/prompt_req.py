"""Build the prompt-caching request with the real SDK and send it to a local echo server (no model)."""
import json, os, threading
from http.server import BaseHTTPRequestHandler, HTTPServer
import anthropic
GOT = {}
class H(BaseHTTPRequestHandler):
    def do_POST(self):
        GOT["body"] = json.loads(self.rfile.read(int(self.headers["content-length"])))
        out = json.dumps({"id": "msg_ex1", "type": "message", "role": "assistant", "model": GOT["body"]["model"],
            "content": [{"type": "text", "text": "example reply"}], "stop_reason": "end_turn", "stop_sequence": None,
            "usage": {"input_tokens": 9, "output_tokens": 2, "cache_creation_input_tokens": 0, "cache_read_input_tokens": 0}}).encode()
        self.send_response(200); self.send_header("content-type", "application/json"); self.send_header("content-length", str(len(out))); self.end_headers(); self.wfile.write(out)
    def log_message(self, *a): pass
srv = HTTPServer(("127.0.0.1", 8819), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
MODEL = os.environ["MODEL"]
client = anthropic.Anthropic(base_url="http://127.0.0.1:8819", api_key="stub")
RULES = "You are Bookshop Helper. Answer only from the help pages."
q = "Can I return a book?"
r = client.messages.create(
    model=MODEL, max_tokens=300,
    system=[{"type": "text", "text": RULES,
        "cache_control": {"type": "ephemeral"}}],
    messages=[{"role": "user", "content": q}])
print(json.dumps(GOT["body"]["system"]))
print(r.usage)
srv.shutdown()
