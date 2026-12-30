"""A local stand-in for the Messages API on 127.0.0.1:8924 (Production #23).
It never calls a real model: it returns one hand-written "example reply" in
the documented Messages response shape. Token counts are example values."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

RETURNS = ("You can return a physical book within 30 days of delivery."
           " Print a free returns label from your account.")
OTHER = "Sorry, I am not sure. Please contact the shop."


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        text = body["messages"][-1]["content"].lower()
        reply = RETURNS if "return" in text else OTHER
        out = {"id": "msg_stub_ep23", "type": "message", "role": "assistant",
               "model": body["model"], "content": [{"type": "text", "text": reply}],
               "stop_reason": "end_turn", "stop_sequence": None,
               "usage": {"input_tokens": 410, "output_tokens": 24}}
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8924), Handler).serve_forever()
