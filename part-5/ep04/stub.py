"""Local stub of the Messages API on 127.0.0.1. It answers with the saved,
hand-written example replies (not output from any real model)."""
import json, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
REPLIES = json.load(open("replies_v1.json"))
BY_Q = {json.loads(l)["question"]: json.loads(l)["id"] for l in open("cases.jsonl")}
class H(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        open("last_request.json", "w").write(json.dumps(body, indent=2))
        q = body["messages"][-1]["content"]
        out = {"id": "msg_example01", "type": "message", "role": "assistant",
               "model": body["model"],
               "content": [{"type": "text", "text": REPLIES[BY_Q[q]]}],
               "stop_reason": "end_turn", "stop_sequence": None,
               "usage": {"input_tokens": 0, "output_tokens": 0}}  # example values
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers(); self.wfile.write(data)
    def log_message(self, *a): pass
HTTPServer(("127.0.0.1", 18944), H).serve_forever()
