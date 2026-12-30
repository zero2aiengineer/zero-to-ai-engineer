"""A local stand-in for the Messages API on 127.0.0.1:8805.

It never calls a real model. It returns hand-written "example replies"
in the documented response shape (id, type, role, model, content,
stop_reason, stop_sequence, usage). Token counts are example values:
one word = one "token" here, which is NOT how real tokenisers count.
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

ITEM = {"rice": "rice", "eggs": "eggs", "milk": "milk"}
# no examples: the shape drifts from message to message
ZERO = {"rice": "Intent: restock. Item: rice.",
        "eggs": "price, eggs",
        "milk": "The user wants to add milk."}
# good examples: one shape every time
FEW = {"rice": "restock | rice", "eggs": "price | eggs",
       "milk": "add | milk"}


def pick(text):
    message = text.rsplit("Message: ", 1)[1]
    key = next((k for k in ITEM if k in message), None)
    if "<example>" not in text:
        return ZERO.get(key, "I am not sure.")
    if "Label: positive" in text:        # examples from another job
        return "negative"
    if "Label: price" not in text:       # every example said restock
        return "restock | " + key
    return FEW.get(key, "other | none")


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        text = body["messages"][-1]["content"]
        reply = pick(text)
        out = {
            "id": "msg_stub01",
            "type": "message",
            "role": "assistant",
            "model": body["model"],
            "content": [{"type": "text", "text": reply}],
            "stop_reason": "end_turn",
            "stop_sequence": None,
            "usage": {"input_tokens": len(text.split()),
                      "output_tokens": len(reply.split())},
        }
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8805), Handler).serve_forever()
