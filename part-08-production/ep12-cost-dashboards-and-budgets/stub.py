"""A local stand-in for the Messages API on 127.0.0.1:8973 (Production #12).
It never calls a real model. It returns a hand-written "example reply" in the
documented Messages response shape. The usage numbers are EXAMPLE VALUES,
picked by the prompt version named in the system prompt (no real tokenizer)."""
import json, re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

USAGE = {  # example values only
    "order-v1": (600, 80, 0, 0),
    "help-v2": (300, 150, 0, 1800),
    "rec-v1": (900, 200, 0, 0),
    "rec-v2": (4500, 480, 0, 0),
}
REPLY = {
    "order": "Your order is on its way.",
    "help": "UK delivery is free on orders over GBP 25.",
    "recommend": "Try The Quiet Garden: calm, short chapters.",
}
N = {"n": 0}


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        N["n"] += 1
        v = re.search(r"\[prompt (\S+)\]", body["system"]).group(1)
        i, o, cw, cr = USAGE[v]
        data = {"id": f"msg_stub_{N['n']:04d}", "type": "message",
                "role": "assistant", "model": body["model"],
                "content": [{"type": "text", "text": REPLY[v.split("-")[0].replace("rec", "recommend")]}],
                "stop_reason": "end_turn", "stop_sequence": None,
                "usage": {"input_tokens": i, "output_tokens": o,
                          "cache_creation_input_tokens": cw,
                          "cache_read_input_tokens": cr}}
        b = json.dumps(data).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("request-id", f"req_stub_{N['n']:04d}")
        self.send_header("content-length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8973), Handler).serve_forever()
