"""Local stand-in for a model API (Production #11). Never calls a real model.

Run twice: `stub.py primary 8971` and `stub.py backup 8972`. It returns
hand-written "example replies" in the documented Messages response shape,
and, on request, a MADE-UP outage in the documented error shape:
  POST /mode {"mode": "ok" | "slow" | 529 | 500 | 429 | 400 | [529, 529, ...]}
A list is used up one status per request, then the stub is healthy again.
"slow" waits 5 s (made-up). Every reply has a made-up 20 ms delay.
GET /stats returns how many requests this stub received.
"""
import json, sys, time, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

NAME, PORT = sys.argv[1], int(sys.argv[2])
STATE = {"mode": "ok", "calls": 0}
LOCK = threading.Lock()
TYPES = {400: "invalid_request_error", 429: "rate_limit_error",
         500: "api_error", 529: "overloaded_error"}
MSGS = {400: "messages: field required", 429: "Number of requests has "
        "exceeded your rate limit (made-up)", 500: "Internal server error",
        529: "Overloaded"}
EXAMPLES = [  # (keyword, reply) -- all example replies
    ("bk-1003", "BK-1003 (Maps of the Sea) was dispatched. International"
     " delivery takes 7-14 working days."),
    ("stock", "Maps of the Sea is out of stock; restock is due 2027-01-08."),
    ("return", "You can return an unread book within 30 days."),
]


def example_reply(text):
    for word, reply in EXAMPLES:
        if word in text.lower():
            return reply
    return "Thanks for asking. Here is what the help pages say."


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        if self.path == "/mode":
            STATE["mode"] = body["mode"]
            return self.send(200, {"ok": True})
        with LOCK:
            STATE["calls"] += 1
            n = STATE["calls"]
            mode = STATE["mode"]
            if isinstance(mode, list):
                mode = mode.pop(0) if mode else "ok"
                if not STATE["mode"]:
                    STATE["mode"] = "ok"
        time.sleep(5 if mode == "slow" else 0.02)
        if isinstance(mode, int):
            extra = {"retry-after": "1"} if mode == 429 else {}
            return self.send(mode, {"type": "error", "error": {
                "type": TYPES[mode], "message": MSGS[mode]},
                "request_id": f"req_{NAME}_{n:04d}"}, extra)
        text = body["messages"][-1]["content"]
        self.send(200, {"id": f"msg_{NAME}_{n:04d}", "type": "message",
                        "role": "assistant", "model": body["model"],
                        "content": [{"type": "text",
                                     "text": example_reply(text)}],
                        "stop_reason": "end_turn", "stop_sequence": None,
                        "usage": {"input_tokens": 40, "output_tokens": 20}})

    def do_GET(self):
        self.send(200, {"name": NAME, "calls": STATE["calls"]})

    def send(self, code, data, extra=None):
        b = json.dumps(data).encode()
        try:
            self.send_response(code)
            self.send_header("content-type", "application/json")
            for k, v in (extra or {}).items():
                self.send_header(k, v)
            self.send_header("content-length", str(len(b)))
            self.end_headers()
            self.wfile.write(b)
        except (BrokenPipeError, ConnectionResetError):
            pass  # the client gave up (timeout); nothing to send to

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
