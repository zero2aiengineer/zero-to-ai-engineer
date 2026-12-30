"""A local stand-in for the Messages API on 127.0.0.1 (port from STUB_PORT). See and Hear #9.

It never calls a real model and never looks at the frames. It counts the blocks that
arrived, writes a summary to last.json, and returns one hand-written "example reply"
in the documented response shape. Token counts in usage are made-up example values.
"""
import json, os
from http.server import BaseHTTPRequestHandler, HTTPServer

REPLY = "00:12.2 a person walks in; 00:12.6 takes BK-1004."


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        content = body["messages"][-1]["content"]
        imgs = [b for b in content if b["type"] == "image"]
        texts = [b["text"] for b in content if b["type"] == "text"]
        seen = {"images": len(imgs), "texts": len(texts),
                "base64_chars": sum(len(b["source"]["data"]) for b in imgs),
                "first": texts[:2], "question": texts[-1]}
        with open("last.json", "w") as f:
            json.dump(seen, f)
        out = {"id": "msg_stub09", "type": "message", "role": "assistant",
               "model": body["model"],
               "content": [{"type": "text", "text": REPLY}],
               "stop_reason": "end_turn", "stop_sequence": None,
               "usage": {"input_tokens": 4000, "output_tokens": 40}}  # example values
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", int(os.environ["STUB_PORT"])), Handler).serve_forever()
