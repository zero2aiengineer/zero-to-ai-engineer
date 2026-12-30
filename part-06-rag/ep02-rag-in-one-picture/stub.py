"""A local stand-in for the Messages API on 127.0.0.1:8802.

It never calls a real model. It returns hand-written "example replies"
in the documented response shape. Token counts are example values
(one word = one "token"), not how real tokenisers count.
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

# (page tag in the prompt, word in the question, example reply)
REPLIES = [
    ("[returns-books]", "return", "30 days, with a free returns label."),
    ("[returns-books-2025]", "return", "14 days. You pay the return postage."),
]
DEFAULT = "I can't find that in these pages."


def pick(text):
    question = text.split("Question:")[-1]
    for tag, word, reply in REPLIES:
        if tag in text and word in question:
            return reply
    return DEFAULT


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        text = body["messages"][-1]["content"]
        reply = pick(text)
        out = {
            "id": "msg_stub01", "type": "message", "role": "assistant",
            "model": body["model"],
            "content": [{"type": "text", "text": reply}],
            "stop_reason": "end_turn", "stop_sequence": None,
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
    HTTPServer(("127.0.0.1", 8802), Handler).serve_forever()
