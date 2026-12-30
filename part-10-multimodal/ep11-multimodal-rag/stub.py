"""A local stand-in for the Messages API on 127.0.0.1 (port from STUB_PORT). See and Hear #11.

It never calls a real model and never looks at the pixels. It picks a hand-written
"example reply" by the first source label in the request and answers in the documented
response shape. One reply (for the gift question) is made up to cite a page that was
not retrieved, to show the citation check. It records what arrived in last.json.
Token counts are example values only.
"""
import json, os
from http.server import BaseHTTPRequestHandler, HTTPServer

REPLIES = {
    "delivery_zones.png": "Canada is a blue zone: 10 working days, GBP 12.99. [delivery_zones.png]",
    "returns_flow.png": "An opened book gets store credit only, not a refund. [returns_flow.png]",
    "returns_flow.png+gift": "A gift is refunded to a gift card. [refunds]",
    "size_table.png": "A medium fits a 98-103 cm chest. [size_table.png]",
}


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        content = body["messages"][-1]["content"]
        seen = [b["type"] if b["type"] == "image" else b["text"][:24] for b in content]
        json.dump(seen, open("last.json", "w"))
        labels = [b["text"][1:].split("]")[0] for b in content if b["type"] == "text" and b["text"].startswith("[")]
        key = next((l for l in labels if l in REPLIES), None)
        if key == "returns_flow.png" and "present" in content[-1]["text"]:
            key += "+gift"
        text = REPLIES.get(key, "I cannot find that in the sources.")
        n_img = sum(b["type"] == "image" for b in content)
        out = {"id": "msg_stub11", "type": "message", "role": "assistant", "model": body["model"],
               "content": [{"type": "text", "text": text}], "stop_reason": "end_turn",
               "stop_sequence": None,
               "usage": {"input_tokens": 700 * n_img + 120, "output_tokens": 30}}  # example values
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
