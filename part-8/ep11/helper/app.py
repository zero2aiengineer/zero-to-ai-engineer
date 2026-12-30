"""Bookshop Helper with fallbacks, on 127.0.0.1:8970 (Production #11).

POST /ask {"q": ...}        -> the full ladder (retry, backup, cache, canned)
POST /ask-naive {"q": ...}  -> one call to the primary, no safety net
POST /config {...}          -> demo switches: route, breaker, reset
GET  /                      -> breaker state and counters
One JSON line per request goes to fallback.log.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import fallback as fb

LOG = open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "fallback.log"), "a")
N = {"req": 0}


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        if self.path == "/config":
            if body.pop("reset", False):
                fb.breaker = fb.Breaker()
                fb.CACHE.clear()
            fb.CONFIG.update(body)
            return self.send(200, fb.CONFIG)
        N["req"] += 1
        rid = f"req_{N['req']:04d}"
        if self.path == "/ask-naive":
            try:
                text = fb.once(fb.primary, fb.PRIMARY, body["q"])
                out, code = {"reply": text}, 200
            except Exception as e:
                out, code = {"error": "Something went wrong"}, 500
                self.log(rid, "naive", None, [fb.label(e)], None, 0)
            return self.send(code, out)
        out = fb.answer(body["q"])
        self.log(rid, out["source"], out["model"], out["trail"],
                 out["route"], out["ms"])
        self.send(200, out)

    def log(self, rid, source, model, trail, route, ms):
        LOG.write(json.dumps({"rid": rid, "route": route, "source": source,
                              "model": model, "trail": trail, "ms": ms}) + "\n")
        LOG.flush()

    def do_GET(self):
        self.send(200, {"breaker": fb.breaker.state(), "requests": N["req"]})

    def send(self, code, data):
        b = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8970), Handler).serve_forever()
