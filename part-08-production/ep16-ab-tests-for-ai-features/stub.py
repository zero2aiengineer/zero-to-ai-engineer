"""A local stand-in for the Messages API on 127.0.0.1:8963 (Production #16).
It never calls a real model. It returns a hand-written "example reply" in the
documented Messages response shape. Usage numbers are EXAMPLE VALUES picked by
the prompt version named in the system prompt. It also sleeps a MADE-UP delay
(help-v2 sends more text, so we made it a little slower)."""
import json, random, re, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

USAGE = {"help-v1": (700, 120), "help-v2": (1600, 140)}   # example values
DELAY = {"help-v1": 0.020, "help-v2": 0.026}              # made-up seconds
REPLY = {  # hand-written example replies, by prompt version and topic
    "help-v1": {"return": "Books can be returned within 30 days.",
                "order": "Please share your order id.",
                "gift": "Yes, we sell gift cards."},
    "help-v2": {"return": "Unused books: 30 days. Free label in your account.",
                "order": "Please share your order id, like BK-1001.",
                "gift": "Yes: gift cards of GBP 10, 25 or 50."}}
N = {"n": 0}


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        N["n"] += 1
        v = re.search(r"\[prompt (\S+)\]", body["system"]).group(1)
        time.sleep(DELAY[v] * random.uniform(0.8, 1.6))   # made-up delay
        i, o = USAGE[v]
        q = body["messages"][-1]["content"].lower()
        topic = next((t for t in REPLY[v] if t in q), "order")
        text = REPLY[v][topic]
        data = {"id": f"msg_stub_{N['n']:05d}", "type": "message",
                "role": "assistant", "model": body["model"],
                "content": [{"type": "text", "text": text}],
                "stop_reason": "end_turn", "stop_sequence": None,
                "usage": {"input_tokens": i, "output_tokens": o,
                          "cache_creation_input_tokens": 0,
                          "cache_read_input_tokens": 0}}
        b = json.dumps(data).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    random.seed(16)
    ThreadingHTTPServer(("127.0.0.1", 8963), Handler).serve_forever()
