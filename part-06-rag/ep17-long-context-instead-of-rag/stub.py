"""A local stand-in for the Messages API on 127.0.0.1.

It never calls a real model. It returns hand-written "example replies"
in the documented response shape. Token counts are example values
(one word = one "token" here, NOT how real tokenisers count)."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer


def pick(text):
    question = text.rsplit("Question:", 1)[-1]
    if "BK-1042" in question:
        if "declined" in text:
            return "Your bank declined the card. Try another."
        return "BK-1042 is probably a network error."
    if "goodwill refund" in question:
        if "GBP 20" in text:
            return "Yes: staff can approve up to GBP 20."
        return "I can't promise one. Please contact us."
    return "I am not sure."


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        text = body["messages"][-1]["content"]
        reply = pick(text)
        out = {
            "id": "msg_stub17", "type": "message", "role": "assistant",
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
    HTTPServer(("127.0.0.1", 8817), Handler).serve_forever()
