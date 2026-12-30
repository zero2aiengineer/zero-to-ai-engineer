"""A local stand-in for the Messages API on 127.0.0.1:18714.

It never calls a real model. POST /v1/messages returns hand-written
"example replies" in the documented response shape; POST
/v1/messages/count_tokens returns {"input_tokens": N}. Counts are example
values: one word = one "token" here, NOT how real tokenisers count.
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer


def pick(text):
    if "<quotes>" in text and "rice" in text:
        return ("<quotes>Day 183: rice 1 USD 4.50</quotes>\n"
                "You bought rice on day 183.")
    if "rice" in text:
        # illustrative miss for the hook scene, labelled on screen
        return "I found no rice in your receipts."
    return "I am not sure what you would like."


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        text = body["messages"][-1]["content"]
        if self.path.endswith("/count_tokens"):
            out = {"input_tokens": len(text.split())}
        else:
            reply = pick(text)
            out = {
                "id": "msg_stub14", "type": "message", "role": "assistant",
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
    HTTPServer(("127.0.0.1", 18714), Handler).serve_forever()
