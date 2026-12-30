"""Local stand-in for a hosted Messages API on 127.0.0.1. It NEVER calls a real model.
It looks up a hand-written EXAMPLE REPLY for the customer's message and returns it in the documented
response shape. usage holds EXAMPLE TOKEN COUNTS: a local tokenizer's estimate (SmolLM2-135M-Instruct),
not the provider's own count."""
import json, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from .data import PROJECT
from .tokens import count

REPLIES = {}
def load():
    REPLIES.clear()
    for name in ("example_replies.jsonl", "example_replies_ep12.jsonl"):   # ep12 file: new set + slice
        f = PROJECT / "teacher" / name
        if f.exists():
            for l in f.open():
                r = json.loads(l); REPLIES[r["text"]] = r["reply"]

class H(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/v1/messages":
            self.send_error(404); return
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        text = body["messages"][-1]["content"]
        reply = REPLIES.get(text, '{"label": "other"}')
        out = {"id": "msg_stub_example", "type": "message", "role": "assistant", "model": body["model"],
               "content": [{"type": "text", "text": reply}], "stop_reason": "end_turn", "stop_sequence": None,
               "usage": {"input_tokens": count(body.get("system", "")) + count(text),
                         "output_tokens": count(reply)}}
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)
    def log_message(self, *a): pass

def start(port=0):
    """Start the stub on 127.0.0.1 in a background thread; returns (server, base_url)."""
    load()
    srv = ThreadingHTTPServer(("127.0.0.1", port), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}"
