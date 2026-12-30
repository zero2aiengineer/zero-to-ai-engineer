"""A local stand-in for the Messages API on 127.0.0.1:18861.

It never calls a real model and never fetches a URL. POST /v1/messages
returns a hand-written "example reply" in the documented response shape;
POST /v1/messages/count_tokens returns {"input_tokens": N}.
Token counts are EXAMPLE values: an image is counted with the docs'
ceil(w/28) * ceil(h/28) rule (no resizing), a PDF page as a made-up
1,500 text + 595 image tokens, and one word of text as one token.
"""
import json, math, base64, struct
from http.server import BaseHTTPRequestHandler, HTTPServer

PORT = 18861


def png_size(raw):
    return struct.unpack(">II", raw[16:24])


def block_tokens(b):
    if b["type"] == "text":
        return len(b["text"].split())
    src = b["source"]
    if src["type"] != "base64":
        return 0
    raw = base64.b64decode(src["data"])
    if b["type"] == "image":
        w, h = png_size(raw)
        return math.ceil(w / 28) * math.ceil(h / 28)
    pages = raw.count(b"/Type /Page\n") or 1
    return pages * (1500 + 595)


def reply_for(blocks):
    kinds = [(b["type"], b.get("source", {}).get("type")) for b in blocks]
    if ("document", "url") in kinds or ("image", "url") in kinds:
        return "The PDF lists eggs, milk and rice."
    if ("document", "base64") in kinds:
        return "Eggs, milk and rice: USD 8.80 in all."
    if ("image", "base64") in kinds:
        return "The receipt total is USD 8.80."
    return "I can only see text."


class Handler(BaseHTTPRequestHandler):
    def send(self, code, obj):
        data = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        blocks = body["messages"][-1]["content"]
        if isinstance(blocks, str):
            blocks = [{"type": "text", "text": blocks}]
        n = sum(block_tokens(b) for b in blocks)
        if self.path.endswith("/count_tokens"):
            return self.send(200, {"input_tokens": n})
        text = reply_for(blocks)
        self.send(200, {
            "id": "msg_stub01", "type": "message", "role": "assistant",
            "model": body["model"],
            "content": [{"type": "text", "text": text}],
            "stop_reason": "end_turn", "stop_sequence": None,
            "usage": {"input_tokens": n, "output_tokens": len(text.split())}})

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
