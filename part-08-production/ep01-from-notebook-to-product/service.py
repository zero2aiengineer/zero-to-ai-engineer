"""Bookshop Helper as a tiny HTTP service on 127.0.0.1:8000 (Production #1).
SERVER=plain: HTTPServer, one request at a time.  SERVER=threads: ThreadingHTTPServer.
LOGS=0: the first version (no timing, no logs, no error handling).
LOGS=1: one JSON log line per request on stderr, and a 502 reply if the model call fails."""
import json, os, sys, time, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from http.server import HTTPServer, ThreadingHTTPServer, BaseHTTPRequestHandler
from helper import ask

LOGS = os.environ.get("LOGS") == "1"
ADDR = ("127.0.0.1", 8000)
IDS = itertools.count(1)

def new_rid():
    return f"r{next(IDS):03d}"

def read_json(handler):
    n = int(handler.headers["Content-Length"])
    return json.loads(handler.rfile.read(n))

def log(rid, user, t0, status, **more):
    ms = round((time.perf_counter() - t0) * 1000)
    line = dict(rid=rid, user=user, ms=ms, status=status, **more)
    print(json.dumps(line), file=sys.stderr, flush=True)

class Handler(BaseHTTPRequestHandler):
    def reply(self, code, obj):
        out = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(out)

    def do_POST(self):
        if not LOGS:
            return self.first_version()
        body = read_json(self)
        user, rid = body["user"], new_rid()
        t0 = time.perf_counter()
        try:
            r = ask(body["question"], user)
        except Exception as e:
            log(rid, user, t0, 502,
                error=type(e).__name__)
            return self.reply(502, {"rid": rid})
        u = r.usage
        log(rid, user, t0, 200, tin=u.input_tokens,
            tout=u.output_tokens)
        self.reply(200, {"answer": r.content[0].text})

    def first_version(self):
        body = read_json(self)
        r = ask(body["question"], body["user"])
        text = r.content[0].text
        self.reply(200, {"answer": text})

    if LOGS:  # our JSON lines replace the default access lines
        def log_message(self, *a):
            pass

if __name__ == "__main__":
    Server = ThreadingHTTPServer if os.environ.get("SERVER") == "threads" else HTTPServer
    Server(ADDR, Handler).serve_forever()
