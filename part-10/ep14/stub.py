"""A local stand-in for the Messages API (See and Hear #14). Never calls a real model.

It does not read the text in the picture. It hashes the image bytes, finds the
receipt in hashes.json and returns the hand-written example reply from
replies_ep14.json in the documented response shape. usage.input_tokens =
the documented image formula ceil(w/28) * ceil(h/28) + 95 (95 is an example
value for the prompt text); output_tokens = 120 (example value).
"""
import base64, hashlib, io, json, math, os
from http.server import BaseHTTPRequestHandler, HTTPServer
from PIL import Image

HASHES = json.load(open("hashes.json"))
REPLIES = json.load(open("replies_ep14.json"))


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        img = next(b for b in body["messages"][-1]["content"] if b["type"] == "image")
        raw = base64.b64decode(img["source"]["data"])
        w, h = Image.open(io.BytesIO(raw)).size
        name = HASHES.get(hashlib.sha256(raw).hexdigest())
        reply = REPLIES.get(name, {"error": "no example reply for this image"})
        data = json.dumps({"id": "msg_stub14", "type": "message", "role": "assistant",
            "model": body["model"], "content": [{"type": "text", "text": json.dumps(reply)}],
            "stop_reason": "end_turn", "stop_sequence": None,
            "usage": {"input_tokens": math.ceil(w / 28) * math.ceil(h / 28) + 95,
                      "output_tokens": 120}}).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", int(os.environ["STUB_PORT"])), Handler).serve_forever()
