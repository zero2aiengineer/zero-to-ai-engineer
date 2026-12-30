"""Bookshop Helper with cost logging and a daily budget (Production #12).
Runs on 127.0.0.1:8972. Every model call's usage is logged to sqlite with our
own labels: customer, feature, prompt version. Before each call it checks
today's spend: alert at 80% of the budget, degrade (no model) at 100%.
Prices and budget are made up."""
import datetime, json, logging, os, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.environ.get("SHOP_DIR", os.path.join(HERE, "..", "shared")))
import anthropic
from costs import connect, log_call, spend, cost
import dashboard
from shop import get_order

logging.basicConfig(format="%(levelname)s %(message)s", level=logging.WARNING)
log = logging.getLogger("helper")
client = anthropic.Anthropic()          # key + base URL from env
MODEL = os.environ["MODEL"]             # pick a current model ID
DB = connect(os.environ.get("DB", os.path.join(HERE, "logs.db")))
BUDGET = float(os.environ.get("DAILY_BUDGET_USD", "1.68"))  # made-up
TODAY = os.environ.get("TODAY", "2026-12-24")   # the shop's 'today'
PROMPT = {"order": "order-v1", "help": "help-v2", "recommend": "rec-v2"}
SYSTEM = "You are Bookshop Helper. Prices in GBP."


def now():
    return datetime.datetime.now().strftime("%H:%M:%S")


def fallback(feature, question):
    """Degraded answer: shop data only, no model call, no cost."""
    if feature == "order":
        return f"Order status: {get_order(question)['status']}"
    if feature == "recommend":
        return "Picks paused today. Staff pick: The Quiet Garden."
    return "Please see our help pages."


def alerted():
    q = "SELECT 1 FROM alerts WHERE day = ?"
    return DB.execute(q, (TODAY,)).fetchone() is not None


def mark_alerted():
    DB.execute("INSERT INTO alerts VALUES (?, '80%')", (TODAY,))
    DB.commit()


def guard():
    spent = spend(DB, TODAY)
    if spent >= BUDGET:
        return "degraded"
    if spent >= 0.8 * BUDGET and not alerted():
        mark_alerted()
        log.warning("budget alert: USD %.4f of "
                    "USD %.2f spent", spent, BUDGET)
    return "model"


def ask(customer, feature, question):
    mode = guard()
    if mode == "degraded":
        return {"mode": mode, "reply":
                fallback(feature, question)}
    v = PROMPT[feature]
    msgs = [{"role": "user", "content": question}]
    resp = client.messages.create(model=MODEL,
        max_tokens=300, messages=msgs,
        system=f"[prompt {v}] " + SYSTEM)
    u = resp.usage.model_dump()
    log_call(DB, f"{TODAY}T{now()}", resp.id,
             customer, feature, v, u)
    return {"mode": mode, "cost_usd": cost(u),
            "reply": resp.content[0].text}


class Handler(BaseHTTPRequestHandler):
    def send(self, code, body, ctype):
        b = body.encode()
        self.send_response(code)
        self.send_header("content-type", ctype)
        self.send_header("content-length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_POST(self):
        req = json.loads(self.rfile.read(int(self.headers["content-length"])))
        out = ask(req["customer"], req["feature"], req["question"])
        self.send(200, json.dumps(out), "application/json")

    def do_GET(self):
        if self.path == "/dashboard":
            self.send(200, dashboard.html(DB), "text/html")
        else:
            self.send(200, dashboard.text(DB), "text/plain")

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    # one thread: requests are handled in turn, so the budget check
    # and the log write cannot interleave
    HTTPServer(("127.0.0.1", 8972), Handler).serve_forever()
