"""A local stand-in for the Messages API on 127.0.0.1:8812.

It never calls a real model. It finds the reply between <reply> tags in
the judge prompt and returns the matching hand-written "example verdict"
from verdicts_ep12.json, in the documented response shape. Token counts
are example values (one word = one "token"), not real tokeniser counts.
"""
import json, re
from http.server import BaseHTTPRequestHandler, HTTPServer

REPLIES = json.load(open("replies_ep12.json"))
VERDICTS = json.load(open("verdicts_ep12.json"))
BY_REPLY = {REPLIES[k]: VERDICTS[k] for k in REPLIES if k != "_note"}


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        text = body["messages"][-1]["content"]
        m = re.search(r"<reply>(.*?)</reply>", text, re.S)
        out_text = BY_REPLY.get(m.group(1) if m else "", "I am not sure.")
        out = {
            "id": "msg_stub12", "type": "message", "role": "assistant",
            "model": body["model"],
            "content": [{"type": "text", "text": out_text}],
            "stop_reason": "end_turn", "stop_sequence": None,
            "usage": {"input_tokens": len(text.split()),
                      "output_tokens": len(out_text.split())},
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
    HTTPServer(("127.0.0.1", 8812), Handler).serve_forever()
