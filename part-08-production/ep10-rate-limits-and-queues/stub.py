"""A local stand-in for the Messages API on 127.0.0.1:8810 (Production #10).

It never calls a real model. Replies are hand-written "example reply" bodies in
the documented shape. It enforces a MADE-UP rate limit so we can watch 429s:
60 requests per minute, kept as a token bucket that holds at most 5 requests
and refills at 1 request per second. Over the limit it answers 429
rate_limit_error with a retry-after header, in the documented error shape.
Each successful reply takes a made-up 0.2 s. Token counts are example values.
"""
import json, math, re, sys, threading, time, datetime, pathlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = pathlib.Path(__file__).resolve().parent
for d in (HERE / "shared", HERE.parent / "shared"):   # scratch dir or code/ep10
    if d.exists():
        sys.path.insert(0, str(d))
from shop import get_order

# made-up limit: 60 a minute, bursts of 5
RATE, SIZE = 1.0, 5
LATENCY = 0.2                # made-up seconds per reply
lock = threading.Lock()
state = {"tokens": SIZE, "t": time.monotonic(), "n": 0}


def take():
    """Refill by elapsed time, then try to take one token."""
    with lock:
        now = time.monotonic()
        state["tokens"] = min(SIZE, state["tokens"] + (now - state["t"]) * RATE)
        state["t"] = now
        state["n"] += 1
        ok = state["tokens"] >= 1
        if ok:
            state["tokens"] -= 1
        tokens = state["tokens"]
    wait = 0 if ok else math.ceil((1 - tokens) / RATE)
    full = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(
        seconds=(SIZE - tokens) / RATE)
    return ok, int(tokens), wait, full.isoformat(timespec="seconds"), state["n"]


def answer(q):
    m = re.search(r"BK-\d{4}", q)
    if m:
        o = get_order(m.group())
        return f"{o['id']} is {o['status']}."
    return "Our help pages cover that."


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        ok, left, wait, full, n = take()
        rid = f"req_example{n:04d}"
        if ok:
            time.sleep(LATENCY)
            q = body["messages"][-1]["content"]
            out = {"id": f"msg_example{n:04d}", "type": "message",
                   "role": "assistant", "model": body["model"],
                   "content": [{"type": "text", "text": answer(q)}],
                   "stop_reason": "end_turn", "stop_sequence": None,
                   "usage": {"input_tokens": len(q.split()),
                             "output_tokens": 4}}
            code = 200
        else:
            out = {"type": "error",
                   "error": {"type": "rate_limit_error",
                             "message": "Example stub: over the made-up "
                                        "limit of 60 requests per minute."},
                   "request_id": rid}
            code = 429
        data = json.dumps(out).encode()
        self.send_response(code)
        self.send_header("content-type", "application/json")
        self.send_header("request-id", rid)
        self.send_header("anthropic-ratelimit-requests-limit", "60")
        self.send_header("anthropic-ratelimit-requests-remaining", str(left))
        self.send_header("anthropic-ratelimit-requests-reset", full)
        if not ok:
            self.send_header("retry-after", str(wait))
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8810), Handler).serve_forever()
