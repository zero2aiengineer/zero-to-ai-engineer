"""A local stand-in for the Messages API on 127.0.0.1:18612, with a toy
prompt cache. It never calls a real model.

Replies are hand-written "example replies" in the documented response
shape (id, type, role, model, content, stop_reason, stop_sequence, usage).
Token counts are example values: one word = one "token" here, which is
NOT how real tokenisers count. The toy cache follows the documented rules
in miniature: the prefix (system blocks up to the one marked with
cache_control) must match exactly; a hit refreshes a 5-minute lifetime;
prefixes under STUB_MINIMUM tokens are not cached and raise no error.
"""
import json, time
from http.server import BaseHTTPRequestHandler, HTTPServer

STUB_MINIMUM = 1024   # the stub's own minimum; real minimums depend on the model
TTL = 300             # seconds
CACHE = {}            # prefix text -> time of last use

REPLIES = [("eggs", "You have 12 eggs."), ("milk", "Yes, 2 milk."),
           ("rice", "Yes, 1 bag of rice.")]


def tokens(text):
    return len(text.split())


def usage(body, question):
    blocks = body.get("system", [])
    if isinstance(blocks, str):
        blocks = [{"type": "text", "text": blocks}]
    marks = [i for i, b in enumerate(blocks) if "cache_control" in b]
    new = tokens(question)
    if not marks:
        return 0, 0, new + sum(tokens(b["text"]) for b in blocks)
    cut = marks[-1] + 1
    prefix = "\n".join(b["text"] for b in blocks[:cut])
    after = sum(tokens(b["text"]) for b in blocks[cut:])
    n = tokens(prefix)
    if n < STUB_MINIMUM:
        return 0, 0, n + after + new
    now = time.time()
    hit = prefix in CACHE and now - CACHE[prefix] < TTL
    CACHE[prefix] = now
    return (0, n, after + new) if hit else (n, 0, after + new)


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        q = body["messages"][-1]["content"]
        text = next((r for k, r in REPLIES if k in q), "I am not sure.")
        write, read, new = usage(body, q)
        out = {
            "id": "msg_stub01", "type": "message", "role": "assistant",
            "model": body["model"],
            "content": [{"type": "text", "text": text}],
            "stop_reason": "end_turn", "stop_sequence": None,
            "usage": {"input_tokens": new, "output_tokens": tokens(text),
                      "cache_creation_input_tokens": write,
                      "cache_read_input_tokens": read},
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
    HTTPServer(("127.0.0.1", 18612), Handler).serve_forever()
