"""A local stand-in for the Messages API on 127.0.0.1:8201 (Production #20).
It never calls a real model. It returns hand-written "example replies" in the
documented Messages response shape; token counts are example values.
It also keeps the raw bytes of the last request body, so we can see exactly
what a provider would have received: GET /_last."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

REPLIES = [("delivered", "It shows as delivered on 24 Nov."),
           ("dispatched", "It is on its way to you.")]
LAST = {"raw": b"{}", "n": 0}


class Handler(BaseHTTPRequestHandler):
    def send(self, data):
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self.send(LAST["raw"])

    def do_POST(self):
        raw = self.rfile.read(int(self.headers["content-length"]))
        LAST["raw"] = raw
        LAST["n"] += 1
        body = json.loads(raw)
        text = body["messages"][-1]["content"]
        reply = next((r for w, r in REPLIES if w in text), "Let me check.")
        self.send(json.dumps({
            "id": f"msg_example_{LAST['n']:04d}", "type": "message",
            "role": "assistant", "model": body["model"],
            "content": [{"type": "text", "text": reply}],
            "stop_reason": "end_turn", "stop_sequence": None,
            "usage": {"input_tokens": 90, "output_tokens": 9}}).encode())

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8201), Handler).serve_forever()
