"""A local stand-in for the Messages API on 127.0.0.1.

It never calls a real model. It returns hand-written "example replies"
in the documented response shape. Token counts are example values
(one word = one "token" here, NOT how real tokenisers count)."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer


def pick(text):
    pages = "help pages:" in text
    if "return a book" in text:
        if not pages:
            return "Most shops allow 14 days, so probably not."
        if "14 days" in text:
            return "You have 14 days, and you pay the postage."
        return "Yes. You have 30 days, with a free label."
    if "BK-1042" in text:
        if not pages:
            return "BK-1042 is probably a network error."
        return "Your bank declined the card. Try another."
    return "I am not sure."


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
    HTTPServer(("127.0.0.1", 8799), Handler).serve_forever()
