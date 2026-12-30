"""Bookshop Helper with an A/B test on its help prompt (Production #16).
Runs on 127.0.0.1:8964. Each customer is put in A or B by hashing their id;
every ask and every outcome event is logged to sqlite with the variant.
Prices are made up: USD 1.80 / USD 9.00 per million input / output tokens."""
import json, os, sqlite3, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import anthropic
from assign import variant

client = anthropic.Anthropic()          # key + base URL from env
MODEL = os.environ["MODEL"]             # pick a current model ID
IN_USD, OUT_USD = 1.80 / 1e6, 9.00 / 1e6  # made-up prices
EXPERIMENTS = {                          # variant -> prompt version
    "help-ab": {"A": "help-v1", "B": "help-v2"},
    "help-aa": {"A": "help-v1", "B": "help-v1"},   # A/A: the same
}
DB = sqlite3.connect(os.environ.get("DB", os.path.join(HERE, "ab.db")),
                     check_same_thread=False)
DB.execute("""CREATE TABLE IF NOT EXISTS events (exp TEXT, day INT,
  customer TEXT, variant TEXT, kind TEXT, ms REAL, usd REAL)""")
LOCK = threading.Lock()


def log(*row):
    with LOCK:
        DB.execute("INSERT INTO events VALUES (?,?,?,?,?,?,?)", row)
        DB.commit()


def ask(exp, day, customer, question):
    v = variant(exp, customer)
    prompt = EXPERIMENTS[exp][v]
    t0 = time.perf_counter()
    r = client.messages.create(
        model=MODEL, max_tokens=300,
        system=f"You are Bookshop Helper. [prompt {prompt}]",
        messages=[{"role": "user", "content": question}])
    ms = (time.perf_counter() - t0) * 1000
    usd = r.usage.input_tokens * IN_USD + r.usage.output_tokens * OUT_USD
    log(exp, day, customer, v, "ask", ms, usd)
    return {"variant": v, "prompt": prompt, "reply": r.content[0].text}


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        b = json.loads(self.rfile.read(int(self.headers["content-length"])))
        if self.path == "/ask":
            out = ask(b["exp"], b["day"], b["customer"], b["q"])
        else:   # /event: kind is 'human' (asked for staff) or 'complaint'
            v = variant(b["exp"], b["customer"])
            log(b["exp"], b["day"], b["customer"], v, b["kind"], None, None)
            out = {"ok": True}
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8964), Handler).serve_forever()
