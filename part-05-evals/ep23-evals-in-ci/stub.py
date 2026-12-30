"""Local stand-in for the Messages API on 127.0.0.1:18923 (Evals #23).

Never calls a real model. POST /v1/messages looks up the user's question
in cases.jsonl and returns that case's hand-written example reply from the
file named by STUB_REPLIES, in the documented response shape, with example
token counts.
"""
import json, os
from http.server import BaseHTTPRequestHandler, HTTPServer

PORT = 18923
CASES = {c["question"]: c["id"] for c in map(json.loads, open("cases.jsonl"))}
REPLIES = json.load(open(os.environ["STUB_REPLIES"]))


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        q = body["messages"][-1]["content"]
        text = REPLIES[CASES[q]]  # example reply
        out = {"id": "msg_stub23", "type": "message", "role": "assistant",
               "model": body["model"],
               "content": [{"type": "text", "text": text}],
               "stop_reason": "end_turn", "stop_sequence": None,
               "usage": {"input_tokens": 400, "output_tokens": 20}}
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
