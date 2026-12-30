"""A local stand-in for the Messages API on 127.0.0.1:18922.

It never calls a real model. POST /v1/messages waits 0.5 s, then returns a
hand-written "example reply" in the documented response shape, with
example token counts in "usage" (input 1490, output 160).
"""
import json, time
from http.server import BaseHTTPRequestHandler, HTTPServer

PORT = 18922
TEXT = "UK delivery takes 3-5 working days."  # example reply


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        time.sleep(0.5)
        out = {"id": "msg_stub22", "type": "message", "role": "assistant",
               "model": body["model"],
               "content": [{"type": "text", "text": TEXT}],
               "stop_reason": "end_turn", "stop_sequence": None,
               "usage": {"input_tokens": 1490, "output_tokens": 160}}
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
