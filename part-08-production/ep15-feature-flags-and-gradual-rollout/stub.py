"""A local stand-in for the Messages API on 127.0.0.1:8151 (Production #15).
It never calls a real model. It returns a hand-written "example reply" in the
documented Messages response shape; token counts are example values.
POST /_mode {"mode": "bad"} starts a MADE-UP incident: the reply now suggests
a book that is out of stock. Nothing paid is called."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

REPLY = {"good": "Try Night Trains: in stock, a calm read.",
         "bad": "Try Maps of the Sea: our top pick."}
S = {"mode": "good", "n": 0}


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        if self.path == "/_mode":
            S["mode"] = body["mode"]
            data = {"mode": S["mode"]}
        else:
            S["n"] += 1
            data = {"id": f"msg_example_{S['n']:05d}", "type": "message",
                    "role": "assistant", "model": body["model"],
                    "content": [{"type": "text", "text": REPLY[S["mode"]]}],
                    "stop_reason": "end_turn", "stop_sequence": None,
                    "usage": {"input_tokens": 120, "output_tokens": 14}}
        b = json.dumps(data).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8151), Handler).serve_forever()
