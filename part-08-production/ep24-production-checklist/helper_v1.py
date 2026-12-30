"""Bookshop Helper, launch build v1 (Production #24). Port: HELPER_PORT.

POST /ask {"customer": "C001", "question": "Where is BK-1001?"}
The model call goes to the local stub (ANTHROPIC_BASE_URL), never a paid API.
MODEL: pick a current model ID from the provider's models page.
Keys live in environment variables, never in code.
Rebuilt in one file for launch; some pieces from earlier episodes are missing.
"""
import json, os, re, sys, time, uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import anthropic
HERE = os.path.dirname(os.path.abspath(__file__))
SHARED = os.path.join(HERE, "shared")
if not os.path.isdir(SHARED):
    SHARED = os.path.join(HERE, "..", "shared")
sys.path[:0] = [SHARED]
from shop import get_order

MODEL = os.environ["MODEL"]
CONFIG = json.load(open(os.environ["HELPER_CONFIG"]))
LOG = os.path.join(HERE, "data", "helper.log")
PROMPT_VERSION = "help-v3"
SYSTEM = "You are Bookshop Helper. Use only the data given."
MAX_LEN = 600
client = anthropic.Anthropic(timeout=CONFIG["timeout_s"], max_retries=1)
ORDER = re.compile(r"BK-\d{4}")


def not_yours(q, who):
    """Another customer's order: refuse in code, no model call."""
    m = ORDER.search(q)
    o = get_order(m.group()) if m else {}
    return "customer" in o and o["customer"] != who


def ask_model(q):
    m = ORDER.search(q)
    data = get_order(m.group()) if m else {}
    r = client.messages.create(
        model=MODEL, max_tokens=200, system=SYSTEM,
        messages=[{"role": "user",
                   "content": f"Data: {json.dumps(data)}\nQuestion: {q}"}])
    return r.content[0].text, r.usage


def log(rec):
    with open(LOG, "a") as f:
        f.write(json.dumps(rec) + "\n")


class Handler(BaseHTTPRequestHandler):
    def reply(self, code, out):
        data = json.dumps(out).encode()
        self.send_response(code)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self.reply(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/ask":
            return self.reply(404, {"error": "not found"})
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        q = body.get("question", "")
        if len(q) > MAX_LEN:
            return self.reply(422, {"error": "question too long"})
        rid = "req_" + uuid.uuid4().hex[:8]
        if not_yours(q, body.get("customer")):
            return self.reply(200, {"request_id": rid, "reply": "Sorry, I can only help with your own orders."})
        t0 = time.perf_counter()
        try:
            text, usage = ask_model(q)
        except Exception:
            return self.reply(500, {"error": "internal error"})
        log({"request_id": rid, "prompt_version": PROMPT_VERSION,
             "customer": body.get("customer"), "question": q,
             "input_tokens": usage.input_tokens,
             "output_tokens": usage.output_tokens,
             "latency_ms": round((time.perf_counter() - t0) * 1000, 1)})
        self.reply(200, {"request_id": rid, "reply": text})

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    port = int(os.environ["HELPER_PORT"])
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
