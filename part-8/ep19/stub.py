"""A local stand-in for the Messages API (Production #19). It never calls a
real model: it returns a hand-written "example reply" in the documented
Messages response shape; token counts are example values.
POST /_delay {"s": 3} adds made-up latency to every reply."""
import json, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(sys.argv[1])
REPLY = "Night Trains is in stock: 21 copies."
S = {"delay": 0.0, "n": 0}


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        if self.path == "/_delay":
            S["delay"] = body["s"]
            data = {"delay": S["delay"]}
        else:
            time.sleep(S["delay"])
            S["n"] += 1
            data = {"id": f"msg_example_{S['n']:05d}", "type": "message",
                    "role": "assistant", "model": body["model"],
                    "content": [{"type": "text", "text": REPLY}],
                    "stop_reason": "end_turn", "stop_sequence": None,
                    "usage": {"input_tokens": 30, "output_tokens": 11}}
        b = json.dumps(data).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
