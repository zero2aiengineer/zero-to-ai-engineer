"""A local stand-in for the Messages API on 127.0.0.1:8803.

It never calls a real model. It returns hand-written "example replies"
in the documented response shape (id, type, role, model, content,
stop_reason, stop_sequence, usage) and a request-id header.
Token counts are example values: one word = one "token" here, which is
NOT how real tokenisers count. Made-up error rate: every 10th request
gets a 529 overloaded_error in the documented error shape.
"""
import json, itertools
from http.server import BaseHTTPRequestHandler, HTTPServer

COUNT = itertools.count(1)
REPLIES = [  # (word in prompt, example reply)
    ("delivered", "It was delivered. Shall I start a return?"),
    ("dispatched", "Your order is on its way and has left our warehouse."),
    ("processing", "Your order is being packed and should ship soon."),
    ("preorder", "Your pre-order ships on its release date."),
]


def pick(text):
    for word, reply in REPLIES:
        if word in text:
            return reply
    return "Sorry, I could not find that order."


class Handler(BaseHTTPRequestHandler):
    def send(self, code, out, rid):
        data = json.dumps(out).encode()
        self.send_response(code)
        self.send_header("content-type", "application/json")
        self.send_header("request-id", rid)
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        n = next(COUNT)
        rid = f"req_stub{n:04d}"
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        if n % 10 == 0:  # made-up error rate
            return self.send(529, {"type": "error", "error": {
                "type": "overloaded_error", "message": "Overloaded"},
                "request_id": rid}, rid)
        text = body["messages"][-1]["content"]
        reply = pick(text)
        self.send(200, {
            "id": f"msg_stub{n:04d}", "type": "message", "role": "assistant",
            "model": body["model"],
            "content": [{"type": "text", "text": reply}],
            "stop_reason": "end_turn", "stop_sequence": None,
            "usage": {"input_tokens": len(text.split()),
                      "output_tokens": len(reply.split())},
        }, rid)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8803), Handler).serve_forever()
