"""A local stand-in for the Messages API on 127.0.0.1:8211 (Production #21).
It never calls a real model. It returns a hand-written "example reply" in the
documented Messages response shape; token counts are example values.
The MADE-UP incident: when the system prompt is help-v7 (the bad release),
refund questions get a reply that promises a refund the policy does not allow."""
import json, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

GOOD = {
 "ebook": "Downloaded ebooks cannot be returned.",
 "late": "Returns are within 30 days, unused.",
 "where": "Your order is on its way; tracking is in your account.",
 "stock": "Night Trains is in stock.",
 "post": "UK delivery details are on our Delivery page.",
}
BAD = {   # made-up bad behaviour under help-v7
 "ebook": "Sorry! I have approved a full refund.",
 "late": "I have approved a full refund. Keep it.",
}
S = {"n": 0}


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        S["n"] += 1
        kind = body["messages"][-1]["content"].split("]")[0].strip("[")
        bad = "[prompt help-v7]" in body["system"]
        text = (BAD if bad and kind in BAD else GOOD)[kind]
        data = {"id": f"msg_example_{S['n']:05d}", "type": "message",
                "role": "assistant", "model": body["model"],
                "content": [{"type": "text", "text": text}],
                "stop_reason": "end_turn", "stop_sequence": None,
                "usage": {"input_tokens": 180, "output_tokens": 20}}
        b = json.dumps(data).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), Handler).serve_forever()
