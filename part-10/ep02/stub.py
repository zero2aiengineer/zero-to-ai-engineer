"""A local stand-in for the Messages API on 127.0.0.1:8102 (See and Hear #2).

It never calls a real model and never looks at the picture's content. It
only reads the image's pixel size, then returns a hand-written "example
reply" in the documented response shape:
  - images 400 px wide or more: an example reply with order BK-1005;
  - smaller images: an example reply that MISREADS the order as BK-1006
    (made up, to show why we check replies against our own data).
Token counts are example values only.
"""
import base64, io, json
from http.server import BaseHTTPRequestHandler, HTTPServer
from PIL import Image

GOOD = {"damage_type": "torn_cover", "order_id": "BK-1005"}
MISREAD = {"damage_type": "torn_cover", "order_id": "BK-1006"}
LAST = {}


class Handler(BaseHTTPRequestHandler):
    def send(self, code, obj):
        data = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):  # GET /last: what the last request looked like
        self.send(200, LAST)

    def do_POST(self):
        size = int(self.headers["content-length"])
        body = json.loads(self.rfile.read(size))
        blocks = body["messages"][-1]["content"]
        img = next(b for b in blocks if b["type"] == "image")
        w, h = Image.open(io.BytesIO(base64.b64decode(img["source"]["data"]))).size
        LAST.clear()
        LAST.update({"body_bytes": size, "order": [b["type"] for b in blocks],
                     "image_px": [w, h], "media_type": img["source"]["media_type"],
                     "has_output_config": "output_config" in body})
        shown = json.loads(json.dumps(body))         # copy, data cut short
        for b in shown["messages"][-1]["content"]:
            if b["type"] == "image":
                b["source"]["data"] = b["source"]["data"][:12] + "..."
        json.dump(shown, open("last_body.json", "w"), indent=1)
        reply = GOOD if w >= 400 else MISREAD
        self.send(200, {"id": "msg_stub02", "type": "message", "role": "assistant",
            "model": body["model"],
            "content": [{"type": "text", "text": json.dumps(reply)}],
            "stop_reason": "end_turn", "stop_sequence": None,
            "usage": {"input_tokens": 1600, "output_tokens": 20}})

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8102), Handler).serve_forever()
