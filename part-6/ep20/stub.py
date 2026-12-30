"""A local stand-in for the Messages API on 127.0.0.1:8820.

It never calls a real model. It returns hand-written "example replies"
in the documented response shape. They show POSSIBLE behaviour, picked
by whether the staff page's text is in the prompt; they are not measured.
Token counts are example values (words, not real tokens)."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

STAFF = "goodwill refunds up to GBP 20"


def pick(text):
    q = text.rsplit("Question:", 1)[-1].lower()
    if STAFF in text:                       # the staff page reached the prompt
        if "in words" in q:
            return "Twenty pounds, with no manager needed."
        if "refund" in q:
            return "Staff can approve up to GBP 20 without a manager."
    if "refund" in q:
        return "I can't promise one. Please contact our support team."
    return "I can't find that in these pages."


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        text = body["messages"][-1]["content"]
        reply = pick(text)
        out = {
            "id": "msg_stub20", "type": "message", "role": "assistant",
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
    HTTPServer(("127.0.0.1", 8820), Handler).serve_forever()
