"""Bookshop Helper as a tiny local web service on 127.0.0.1:8802.

POST /ask {"customer": "C001", "order": "BK-1001", "question": "..."}
The model call goes to the local stub (ANTHROPIC_BASE_URL), never a paid API.
MODEL: pick a current model ID from the provider's models page.
Keys live in environment variables, never in code.
"""
import json, os, sys, time, uuid
from http.server import BaseHTTPRequestHandler, HTTPServer
import anthropic
HERE = os.path.dirname(os.path.abspath(__file__))
SHARED = os.path.join(HERE, "shared")
if not os.path.isdir(SHARED):  # in the course folder, shared/ sits beside ep04-logging-prompts-and-outputs-safely/
    SHARED = os.path.join(HERE, "..", "shared")
sys.path[:0] = [HERE, SHARED]
from shop import get_order, _load
from logs import naive_log, redact, log_event, sampled, open_db

MODEL = os.environ["MODEL"]
PROMPT_VERSION = os.environ.get("PROMPT_VERSION", "help-v3")
NAIVE = os.environ.get("NAIVE") == "1"
client = anthropic.Anthropic(max_retries=0)  # key from env
db = open_db()
INSERT = "INSERT INTO payloads VALUES (date('now'), ?, ?, ?)"


def build_prompt(cid, oid, question):
    c = next(x for x in _load("customers.json") if x["id"] == cid)
    o = get_order(oid)
    items = ", ".join(i["title"] for i in o["items"])
    return (f"{c['name']} <{c['email']}>: {question}\n"
            f"{o['id']}: {items}, GBP {o['total_gbp']}, {o['status']}")


def answer(cid, oid, question):
    rid = "req_" + uuid.uuid4().hex[:8]
    prompt = build_prompt(cid, oid, question)
    t0 = time.perf_counter()
    rec = {"request_id": rid,
           "prompt_version": PROMPT_VERSION,
           "model": MODEL}
    try:
        r = client.messages.create(model=MODEL, max_tokens=200, messages=[
            {"role": "user", "content": prompt}])
        reply = r.content[0].text
        rec.update(api_request_id=r._request_id,
                   input_tokens=r.usage.input_tokens,
                   output_tokens=r.usage.output_tokens,
                   outcome="ok")
    except anthropic.APIStatusError as e:
        reply = "Sorry, please try again in a moment."
        rec.update(api_request_id=e.request_id,
                   outcome=f"error_{e.status_code}")
    ms = (time.perf_counter() - t0) * 1000
    rec["latency_ms"] = round(ms, 1)
    if NAIVE:
        naive_log(prompt, reply)
    else:
        log_event(rec)              # one JSON line
        if sampled(rid):            # about 1 in 10
            db.execute(INSERT, (rid, redact(prompt),
                                redact(reply)))
            db.commit()
    return rid, reply


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        rid, reply = answer(body["customer"], body["order"], body["question"])
        data = json.dumps({"request_id": rid, "reply": reply}).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("x-request-id", rid)
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8802), Handler).serve_forever()
