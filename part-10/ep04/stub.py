"""A local stand-in for the Messages API on 127.0.0.1:8104 (See and Hear #4).

It never calls a real model and never reads the text in the picture. It
only reads the image's pixel size and returns a hand-written "example reply"
in the documented response shape:
  - images 200 px wide or more: an example reply with the right fields;
  - smaller images: an example reply that MISREADS the total as 28.98
    (made up; the vision docs warn about very small images under 200 pixels).
Token counts are example values only.
"""
import base64, io, json
from http.server import BaseHTTPRequestHandler, HTTPServer
from PIL import Image

GOOD = {"order_id": "BK-1006", "subtotal_gbp": 28.99, "postage_gbp": 9.99, "total_gbp": 38.98}
MISREAD = dict(GOOD, total_gbp=28.98)


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        img = next(b for b in body["messages"][-1]["content"] if b["type"] == "image")
        w, h = Image.open(io.BytesIO(base64.b64decode(img["source"]["data"]))).size
        reply = GOOD if w >= 200 else MISREAD
        data = json.dumps({"id": "msg_stub04", "type": "message", "role": "assistant",
            "model": body["model"],
            "content": [{"type": "text", "text": json.dumps(reply)}],
            "stop_reason": "end_turn", "stop_sequence": None,
            "usage": {"input_tokens": 600, "output_tokens": 40}}).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8104), Handler).serve_forever()
