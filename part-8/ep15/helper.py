"""Bookshop Helper on 127.0.0.1:8150 (Production #15).

GET /recs?c=C001  book picks for one customer
GET /health       process id and uptime (to show nothing restarted)
The model is a local stub that returns example replies; nothing paid is called.
"""
import json, os, sys, time, pathlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs
import anthropic
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from flags import on

HERE = pathlib.Path(__file__).resolve().parent
SHARED = next(d for d in (HERE / "shared", HERE.parent / "shared") if d.exists())
STOCK = json.loads((SHARED / "stock.json").read_text())
MODEL = os.environ["MODEL"]   # pick a current model ID from the models page
llm = anthropic.Anthropic(max_retries=0)   # key and base URL from env
REC_PROMPT = ("[prompt rec-v1] You are Bookshop Helper. Suggest ONE book "
              "from this stock list, in one short line.")
T0 = time.time()


def top_picks():
    """What every shopper had before: the two books with most stock."""
    top = sorted(STOCK, key=lambda b: -b["in_stock"])
    names = [b["title"] for b in top[:2]]
    return "Top picks: " + ", ".join(names)


def ai_picks(cid):
    """The new AI feature: one pick from the model (stub: example reply)."""
    r = llm.messages.create(
        model=MODEL, max_tokens=100, system=REC_PROMPT,
        messages=[{"role": "user", "content": f"Pick a book for {cid}."}])
    return r.content[0].text


def recs(cid):
    if on("recs", cid):   # read at request time
        side, text = "new", ai_picks(cid)
    else:
        side, text = "old", top_picks()
    return {"side": side, "text": text}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        u = urlparse(self.path)
        if u.path == "/recs":
            out = recs(parse_qs(u.query)["c"][0])
        elif u.path == "/health":
            out = {"pid": os.getpid(), "up_s": round(time.time() - T0)}
        else:
            self.send_error(404)
            return
        b = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8150
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
