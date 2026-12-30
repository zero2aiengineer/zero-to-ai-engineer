# A local stand-in for the Messages API, on 127.0.0.1 only.
# It logs what arrives and sends back a hand-written
# "example reply" in the documented response shape.
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

TEXT = "You have 12 eggs."

class Stub(BaseHTTPRequestHandler):
    def do_POST(self):
        size = int(self.headers["content-length"])
        body = json.loads(self.rfile.read(size))
        print(self.command, self.path, flush=True)
        for h in ("authorization", "anthropic-version", "content-type"):
            print(f"{h}: {self.headers[h]}", flush=True)
        print("body keys:", list(body), flush=True)
        short = body["max_tokens"] < 5
        reply = {
            "id": "msg_example123",
            "type": "message",
            "role": "assistant",
            "model": body["model"],
            "content": [{"type": "text",
                         "text": "You have" if short else TEXT}],
            "stop_reason": "max_tokens" if short else "end_turn",
            "stop_sequence": None,
            "usage": {"input_tokens": 40,
                      "output_tokens": 2 if short else 7},
        }
        out = json.dumps(reply).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(out)))
        self.end_headers()
        self.wfile.write(out)

    def log_message(self, *args):
        pass

HTTPServer(("127.0.0.1", 47801), Stub).serve_forever()
