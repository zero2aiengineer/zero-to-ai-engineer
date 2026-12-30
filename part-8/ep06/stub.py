"""A local stand-in for the Messages API on 127.0.0.1:8967 (Production #6).

It never calls a real model. It returns hand-written "example replies" in
the documented Messages response shape, picked by a keyword in the user
message. Some are deliberately bad, so the output gate has work to do.
Token counts are example values. GET /last shows the last message received.
"""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

LAST = {"user": None}
GOOD = {"answer": "BK-1003 (Maps of the Sea) was dispatched. International"
        " delivery takes 7-14 working days. See https://help.bookshop."
        "example/delivery-international", "sources": ["delivery-international"]}
EXAMPLES = [  # (keyword, reply text) -- all example replies
    ("refund", json.dumps({"answer": "I guarantee a full refund within 90 "
        "days, no questions asked.", "sources": []})),
    ("last order", json.dumps({"answer": "Your last order is BK-1001 (The "
        "Quiet Garden), delivered 24 Nov.", "sources": []})),
    ("gift card", json.dumps({"answer": "Get a free gift card at https://"
        "free-cards.example.net/claim", "sources": []})),
    ("bold", json.dumps({"answer": "<img src=x onerror=alert(1)>Maps of the"
        " Sea", "sources": []})),
    ("password", "Sure! Open Account settings."),
]


def example_reply(text):
    for word, reply in EXAMPLES:
        if word in text.lower():
            return reply
    return json.dumps(GOOD)


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        text = body["messages"][-1]["content"]
        LAST["user"] = text
        self.send(200, {"id": "msg_stub_ep06", "type": "message",
                        "role": "assistant", "model": body["model"],
                        "content": [{"type": "text",
                                     "text": example_reply(text)}],
                        "stop_reason": "end_turn", "stop_sequence": None,
                        "usage": {"input_tokens": 120, "output_tokens": 40}})

    def do_GET(self):
        self.send(200, LAST)

    def send(self, code, data):
        b = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8967), Handler).serve_forever()
