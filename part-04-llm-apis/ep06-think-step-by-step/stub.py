"""A local stand-in for the Messages API on 127.0.0.1:18606.

It never calls a real model. It returns hand-written "example replies"
in the documented response shape (id, type, role, model, content,
stop_reason, stop_sequence, usage). With a "thinking" field in the
request it puts a thinking block (no text, a placeholder signature)
before the text block, as the thinking docs show. Token counts are
example values: one word = one "token" here, which is NOT how real
tokenisers count; the thinking block counts as 40 example tokens.
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

STEPS = ("30 - 12 = 18 more eggs.\n"
         "18 / 12 = 1.5, so buy 2 boxes.\n"
         "2 x USD 3.20 = USD 6.40.")

# (text that must appear in the user message, example reply)
REPLIES = [
    ("<answer>", STEPS + "\n<answer>6.40</answer>"),
    ("Think step by step", STEPS),
    ("Q: I need 5 milks", STEPS),
    ("30 eggs", "USD 4.80."),
]
THINKING_TOKENS = 40


def pick(text, thinking):
    if thinking:
        return "You need 2 more boxes: USD 6.40."
    for need, reply in REPLIES:
        if need in text:
            return reply
    return "I am not sure what you would like."


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        text = body["messages"][-1]["content"]
        thinking = "thinking" in body
        reply = pick(text, thinking)
        content = [{"type": "text", "text": reply}]
        out_tokens = len(reply.split())
        if thinking:
            content.insert(0, {"type": "thinking", "thinking": "",
                               "signature": "stub-signature-not-real"})
            out_tokens += THINKING_TOKENS
        out = {
            "id": "msg_stub06",
            "type": "message",
            "role": "assistant",
            "model": body["model"],
            "content": content,
            "stop_reason": "end_turn",
            "stop_sequence": None,
            "usage": {"input_tokens": len(text.split()),
                      "output_tokens": out_tokens},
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
    HTTPServer(("127.0.0.1", 18606), Handler).serve_forever()
