"""A local stand-in for the Claude API on 127.0.0.1:8918 (Production #18).

It never calls a real model. Every reply is a hand-written "example reply" in
the documented response shape. Made-up, labelled behaviour:
  - each POST /v1/messages takes 0.4 s (made-up latency, to make a slow job);
  - Message Batches (create / retrieve / results) follow the documented shapes;
    a batch "processes" for 3 s (made-up), then ends; results come back
    shuffled, because the docs say order is not guaranteed.
Token counts are example values. GET /calls reports how many model calls ran.
"""
import json, random, re, threading, time, uuid
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = 8918
CALLS = {"n": 0}
LOCK = threading.Lock()
BATCHES = {}


def now():
    return datetime.now(timezone.utc)


def iso(t):
    return t.isoformat().replace("+00:00", "Z") if t else None


def reply_text(user):
    """Hand-written rules standing in for a model (example replies)."""
    if user.startswith("Tag this review"):
        r = user.split(": ", 1)[1].lower()
        late = "late" in r or "slow delivery" in r
        bad = any(w in r for w in ("late", "bent", "not for me", "thin"))
        if late:
            return "delivery"
        return "negative" if bad else "positive"
    m = re.search(r"Title: (.*)\n(.*)", user)
    first = m.group(2).split(". ")[0].rstrip(".")
    return f"{m.group(1)}: {first}."


def message(model, text):
    with LOCK:
        CALLS["n"] += 1
        n = CALLS["n"]
    return {"id": f"msg_example{n:05d}", "type": "message", "role": "assistant",
            "model": model, "content": [{"type": "text", "text": text}],
            "stop_reason": "end_turn", "stop_sequence": None,
            "usage": {"input_tokens": 120, "output_tokens": 5}}


def batch_view(b):
    ended = b["ended_at"] is not None
    n = len(b["requests"])
    return {"id": b["id"], "type": "message_batch",
            "processing_status": "ended" if ended else "in_progress",
            "request_counts": {"processing": 0 if ended else n,
                               "succeeded": n if ended else 0,
                               "errored": 0, "canceled": 0, "expired": 0},
            "ended_at": iso(b["ended_at"]), "created_at": iso(b["created_at"]),
            "expires_at": iso(b["created_at"] + timedelta(hours=24)),
            "cancel_initiated_at": None, "archived_at": None,
            "results_url": (f"http://127.0.0.1:{PORT}/v1/messages/batches/"
                            f"{b['id']}/results") if ended else None}


def run_batch(b):
    time.sleep(3)  # made-up processing time
    out = []
    for r in b["requests"]:
        p = r["params"]
        text = reply_text(p["messages"][-1]["content"])
        out.append({"custom_id": r["custom_id"],
                    "result": {"type": "succeeded",
                               "message": message(p["model"], text)}})
    random.Random(7).shuffle(out)
    b["results"] = out
    b["ended_at"] = now()


class Handler(BaseHTTPRequestHandler):
    def send(self, obj, ctype="application/json"):
        data = obj if isinstance(obj, bytes) else json.dumps(obj).encode()
        self.send_response(200)
        self.send_header("content-type", ctype)
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        if self.path == "/v1/messages":
            time.sleep(0.4)  # made-up latency
            text = reply_text(body["messages"][-1]["content"])
            return self.send(message(body["model"], text))
        if self.path == "/v1/messages/batches":
            bid = "msgbatch_example" + uuid.uuid4().hex[:8]
            b = {"id": bid, "requests": body["requests"], "created_at": now(),
                 "ended_at": None, "results": None}
            BATCHES[bid] = b
            threading.Thread(target=run_batch, args=(b,), daemon=True).start()
            return self.send(batch_view(b))
        self.send_error(404)

    def do_GET(self):
        if self.path == "/calls":
            return self.send(CALLS)
        m = re.fullmatch(r"/v1/messages/batches/([\w]+)(/results)?", self.path)
        if not m or m.group(1) not in BATCHES:
            return self.send_error(404)
        b = BATCHES[m.group(1)]
        if m.group(2):
            lines = "\n".join(json.dumps(x) for x in b["results"]) + "\n"
            return self.send(lines.encode(), "application/binary")
        return self.send(batch_view(b))

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
