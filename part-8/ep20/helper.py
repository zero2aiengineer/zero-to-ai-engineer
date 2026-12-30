"""Bookshop Helper as a local web service on 127.0.0.1:8200 (Production #20).

POST /ask {"customer": "C001", "order": "BK-1001", "question": "..."}
POST /feedback {"request_id": "...", "customer": "C001", "rating": "down", "comment": "..."}
The model call goes to the local stub (ANTHROPIC_BASE_URL), never a paid API.
MODEL: pick a current model ID from the provider's models page.
Keys live in environment variables, never in code.
MINIMISE=1 sends only the fields the question needs.
"""
import hashlib, json, os, re, sys, time, uuid
from http.server import BaseHTTPRequestHandler, HTTPServer
import anthropic
HERE = os.path.dirname(os.path.abspath(__file__))
SHARED = os.path.join(HERE, "shared")
if not os.path.isdir(SHARED):
    SHARED = os.path.join(HERE, "..", "shared")
sys.path[:0] = [HERE, SHARED]
from shop import get_order, _load, TODAY
from stores import setup, h, LOG, CACHE, EVALS

MODEL = os.environ["MODEL"]
MINIMISE = os.environ.get("MINIMISE") == "1"
SALT = os.environ["USER_SALT"]        # a secret, from the environment
client = anthropic.Anthropic(max_retries=0)  # key from env
db = setup()
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")


def build_full(cid, oid, q):
    """Before: whole records, because it was easy."""
    c = next(x for x in _load("customers.json") if x["id"] == cid)
    o = get_order(oid)
    return ({"user_id": c["email"]},
            f"Customer: {json.dumps(c)}\n"
            f"Order: {json.dumps(o)}\nQuestion: {q}")


NEED = ("id", "status", "delivered", "shipping")


def build_min(cid, oid, q):
    """After: only what "where is my order?" needs."""
    o = get_order(oid)
    keep = {k: o[k] for k in NEED if k in o}
    opaque = h(SALT + cid)[:16]    # not the email
    return ({"user_id": opaque},
            f"Order: {json.dumps(keep)}\n"
            f"Question: {EMAIL.sub('[EMAIL]', q)}")


def answer(cid, oid, q):
    rid = "req_" + uuid.uuid4().hex[:8]
    if get_order(oid).get("customer") != cid:
        return rid, "Sorry, I can only help with your own orders."
    meta, prompt = (build_min if MINIMISE else build_full)(cid, oid, q)
    key = hashlib.sha256(prompt.encode()).hexdigest()[:12]
    hit = CACHE / f"{key}.json"
    t0 = time.perf_counter()
    if hit.exists():
        reply = json.loads(hit.read_text())["reply"]
    else:
        r = client.messages.create(
            model=MODEL, max_tokens=200, metadata=meta,
            messages=[{"role": "user", "content": prompt}])
        reply = r.content[0].text
        hit.write_text(json.dumps({"day": TODAY, "question": q,
                                   "reply": reply}))
    ms = round((time.perf_counter() - t0) * 1000, 1)
    db.execute("INSERT INTO chats VALUES (?,?,?,?,?)",
               (TODAY, rid, cid, q, reply))
    db.commit()
    with open(LOG, "a") as f:
        f.write(json.dumps({"day": TODAY, "request_id": rid,
                            "customer": cid, "latency_ms": ms}) + "\n")
    return rid, reply


def feedback(b):
    db.execute("INSERT INTO feedback VALUES (?,?,?,?,?)",
               (TODAY, b["request_id"], b["customer"], b["rating"],
                b.get("comment", "")))
    db.commit()
    if b["rating"] == "down":          # Production #17: a new eval case
        q = db.execute("SELECT question FROM chats WHERE request_id=?",
                       (b["request_id"],)).fetchone()[0]
        with open(EVALS, "a") as f:
            f.write(json.dumps({"customer": b["customer"], "question": q,
                                "note": b.get("comment", "")}) + "\n")
    return {"ok": True}


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        if self.path == "/feedback":
            out = feedback(body)
        else:
            rid, reply = answer(body["customer"], body["order"], body["question"])
            out = {"request_id": rid, "reply": reply}
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8200), Handler).serve_forever()
