"""A local stand-in for the Messages API on 127.0.0.1:18437.

It never calls a real model. It returns hand-written "example replies"
in the documented response shape (id, type, role, content, stop_reason,
stop_sequence, usage). Token counts are made-up example values.
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

# (words that must all appear in the user message, example reply)
REPLIES = [
    (["friendly sentence"], "The pantry cost USD 8.80."),
    (["only the number"], "8.80"),
    (["not listed", "flour"], '{"total": null}'),
    (["JSON"], '{"total": 8.80}'),
]


def pick(text):
    for need, reply in REPLIES:
        if all(w in text for w in need):
            return reply
    return "I am not sure what you would like."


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
            "usage": {"input_tokens": 60, "output_tokens": 8},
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
    HTTPServer(("127.0.0.1", 18437), Handler).serve_forever()
