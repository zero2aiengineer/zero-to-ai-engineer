"""Bookshop Helper with feedback endpoints (Production #17).
Runs on 127.0.0.1:8978. Every answer gets a request_id and is stored with
its prompt version. POST /feedback ties a thumbs up/down to that id.
Implicit signals (rephrase, asked_human, staff_edit) are logged too."""
import datetime, difflib, json, logging, os, re, sys, time
from http.server import BaseHTTPRequestHandler, HTTPServer
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import anthropic
from store import connect, topic_of

logging.basicConfig(format="%(levelname)s %(message)s")
log = logging.getLogger("helper")
log.setLevel(logging.INFO)
client = anthropic.Anthropic()          # key + base URL from env
MODEL = os.environ["MODEL"]             # pick a current model ID
DB = connect(os.environ.get("DB", os.path.join(HERE, "live.db")))
TODAY = "2026-12-24"                    # the shop's 'today'
PROMPT = {"returns": os.environ.get("RETURNS_PROMPT", "help-v3"),
          "delivery": "help-v2", "orders": "order-v1",
          "other": "help-v2"}
HUMAN = re.compile(r"\b(human|person|agent)\b", re.I)
LAST = {}                               # session -> (id, topic, time)


def ts():
    return f"{TODAY}T{datetime.datetime.now():%H:%M:%S}"


def new_id():
    n = DB.execute("SELECT COUNT(*) FROM requests").fetchone()[0]
    return f"rq-{n + 1:04d}"


def signal(rid, kind, detail=""):
    DB.execute("INSERT INTO signals VALUES (?,?,?,?)",
               (rid, ts(), kind, detail))
    DB.commit()
    log.info("signal=%s request_id=%s%s", kind, rid,
             " " + detail if detail else "")


def implicit(session, topic, question):
    prev = LAST.get(session)
    if not prev:
        return
    pid, ptopic, pt = prev
    if HUMAN.search(question):         # implicit()
        signal(pid, "asked_human")
    elif topic == ptopic and time.time() - pt < 120:
        signal(pid, "rephrase")


def ask(session, question, channel="chat"):
    topic = topic_of(question)
    implicit(session, topic, question)
    v = PROMPT[topic]
    resp = client.messages.create(model=MODEL,
        max_tokens=300, system=f"[prompt {v}] Bookshop Helper.",
        messages=[{"role": "user", "content": question}])
    rid, reply = new_id(), resp.content[0].text
    DB.execute("INSERT INTO requests VALUES (?,?,?,?,?,?,?,?)",
               (rid, ts(), session, channel, topic, v,
                question, reply))
    DB.commit()
    LAST[session] = (rid, topic, time.time())
    return {"request_id": rid, "prompt_version": v,
            "reply": reply}


FIND = "SELECT prompt_version, topic FROM requests WHERE id = ?"
BAD_RATING = "rating must be up or down"
SAVE = "INSERT INTO feedback VALUES (?,?,?)"


def feedback(rid, rating):
    row = DB.execute(FIND, (rid,)).fetchone()
    if row is None:
        return 404, {"error": "unknown request_id"}
    if rating not in ("up", "down"):
        return 400, {"error": BAD_RATING}
    DB.execute(SAVE, (rid, ts(), rating))
    DB.commit()
    v, topic = row
    return 200, dict(request_id=rid, rating=rating,
                     prompt_version=v, topic=topic)


def staff_send(rid, text):
    row = DB.execute("SELECT reply FROM requests WHERE id = ?",
                     (rid,)).fetchone()
    if row is None:
        return 404, {"error": "unknown request_id"}
    sim = difflib.SequenceMatcher(None, row[0], text).ratio()
    if sim < 0.9:
        signal(rid, "staff_edit", f"similarity={sim:.2f}")
    return 200, {"request_id": rid, "edited": sim < 0.9,
                 "similarity": round(sim, 2)}


class Handler(BaseHTTPRequestHandler):
    def reply(self, code, body):
        b = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_POST(self):
        n = int(self.headers.get("content-length", 0))
        d = json.loads(self.rfile.read(n) or b"{}")
        if self.path == "/ask":
            self.reply(200, ask(d["session"], d["question"],
                                d.get("channel", "chat")))
        elif self.path == "/feedback":
            self.reply(*feedback(d.get("request_id"), d.get("rating")))
        elif self.path == "/send":
            self.reply(*staff_send(d.get("request_id"), d.get("text", "")))
        else:
            self.reply(404, {"error": "not found"})

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8978), Handler).serve_forever()
