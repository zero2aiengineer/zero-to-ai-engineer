"""A local stand-in for the Messages API on 127.0.0.1.

It never calls a real model. It returns hand-written "example replies"
in the documented response shape (id, type, role, model, content,
stop_reason, stop_sequence, usage). The token counts are EXAMPLE VALUES
written by hand (60 input tokens for every request; a fixed output count
per reply), not what any real tokeniser would give.
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

# (words that must appear in the user message, example reply, output tokens)
REPLIES = [
    ("How many eggs", "There are 12 eggs.", 8),
    ("all about my eggs",
     "You have 12 eggs, bought for USD 3.20 in total, so each egg "
     "cost about 27 cents. Eggs keep for three to five weeks in the "
     "fridge... (example reply continues)", 200),
]


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        text = body["messages"][-1]["content"]
        reply, out_tok = "I am not sure.", 4
        for need, r, n in REPLIES:
            if need in text:
                reply, out_tok = r, n
                break
        out = {
            "id": "msg_stub10",
            "type": "message",
            "role": "assistant",
            "model": body["model"],
            "content": [{"type": "text", "text": reply}],
            "stop_reason": "end_turn",
            "stop_sequence": None,
            "usage": {"input_tokens": 60, "output_tokens": out_tok},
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
    HTTPServer(("127.0.0.1", 18710), Handler).serve_forever()
