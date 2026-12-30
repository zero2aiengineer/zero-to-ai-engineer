"""A local stand-in for the Messages API on 127.0.0.1:8801 (Production #1).

It never calls a real model. Every reply is a hand-written "example reply"
in the documented response shape. Token counts are example values only.

To show what goes wrong in production, it adds MADE-UP trouble:
  - every reply waits a made-up 0.4 to 1.0 s (seeded by the user id);
  - users in SLOW wait a made-up 4 s more;
  - users in DOWN always get a 529 overloaded_error, in the documented
    error shape, as if the provider were overloaded for them.
None of this is how a real provider behaves; it is labelled made-up.
"""
import json, random, threading, time
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SLOW = {"u04", "u16"}   # made-up: these users hit a slow reply
DOWN = {"u05", "u18"}   # made-up: these users hit an overloaded provider

TRIES = Counter()       # stub-side count of calls per user (GET /attempts)
LOCK = threading.Lock()

REPLIES = [  # (text that must appear in the user message, example reply)
    ("BK-1001", "Order BK-1001 was delivered on 24 November."),
    ("BK-1002", "BK-1002 is an ebook; it was ready to download on 1 December."),
    ("BK-1003", "BK-1003 has been dispatched. International delivery takes 7-14 working days."),
    ("BK-1004", "BK-1004 is still being processed. It should be dispatched soon."),
    ("BK-1006", "BK-1006 was delivered on 12 December."),
    ("BK-1007", "BK-1007 is a pre-order. The Long Tide is released on 14 February 2027."),
    ("ebook", "Ebooks cannot be returned once downloaded."),
    ("return", "You can return unused physical books within 30 days of delivery."),
    ("UK", "Standard UK delivery takes 3-5 working days from dispatch."),
]


def pick(text):
    for need, reply in REPLIES:
        if need in text:
            return reply
    return "Sorry, I am not sure. Please contact the shop."


class Handler(BaseHTTPRequestHandler):
    def send(self, code, obj):
        data = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):  # GET /attempts[?reset=1]: calls per user so far
        with LOCK:
            out = dict(sorted(TRIES.items()))
            if self.path.endswith("?reset=1"):
                TRIES.clear()
            self.send(200, out)

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        user = body.get("metadata", {}).get("user_id", "anon")
        with LOCK:
            TRIES[user] += 1
        if user in DOWN:
            time.sleep(0.2)
            return self.send(529, {"type": "error",
                "error": {"type": "overloaded_error", "message": "Overloaded"},
                "request_id": "req_stub01_" + user})
        wait = random.Random(user).uniform(0.4, 1.0) + (4.0 if user in SLOW else 0)
        time.sleep(wait)
        text = pick(body["messages"][-1]["content"])
        self.send(200, {"id": "msg_stub01_" + user, "type": "message",
            "role": "assistant", "model": body["model"],
            "content": [{"type": "text", "text": text}],
            "stop_reason": "end_turn", "stop_sequence": None,
            "usage": {"input_tokens": 900, "output_tokens": len(text) // 4}})

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8801), Handler).serve_forever()
