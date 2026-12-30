"""A local stand-in for the Messages API on 127.0.0.1 (port from STUB_PORT).

It never calls a real model. It returns one hand-written "example reply" in the
documented response shape (id, type, role, model, content, stop_reason,
stop_sequence, usage). The token counts are made-up example values.
It also writes what arrived (block types, base64 length) to last.json.
"""
import json, os
from http.server import BaseHTTPRequestHandler, HTTPServer

REPLY = "Total: GBP 13.98, order BK-1001, PAID."


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        seen = []
        for b in body["messages"][-1]["content"]:
            if b["type"] == "image":
                s = b["source"]
                seen.append(f'image {s["media_type"]} {s["type"]}, {len(s["data"])} chars')
            else:
                seen.append(f'text: {b["text"]}')
        with open("last.json", "w") as f:
            json.dump(seen, f)
        out = {
            "id": "msg_stub01", "type": "message", "role": "assistant",
            "model": body["model"],
            "content": [{"type": "text", "text": REPLY}],
            "stop_reason": "end_turn", "stop_sequence": None,
            "usage": {"input_tokens": 400, "output_tokens": 20},  # example values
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
    HTTPServer(("127.0.0.1", int(os.environ["STUB_PORT"])), Handler).serve_forever()
