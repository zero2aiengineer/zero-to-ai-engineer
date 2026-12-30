"""Bookshop Helper on 127.0.0.1:8210 (Production #21).
POST /ask {"cid": "U001", "kind": "ebook"}  one help question
The prompt is read from the 'production' alias on every request, and every
reply is logged as one JSON line in helper.log (no names or emails: ids only).
The model is a local stub that returns example replies; nothing paid is called."""
import json, os, sys, pathlib, itertools
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import anthropic
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from prompts import current, now

HERE = pathlib.Path(__file__).resolve().parent
LOG = HERE / "helper.log"
MODEL = os.environ["MODEL"]   # pick a current model ID from the models page
llm = anthropic.Anthropic(max_retries=0)   # key and base URL from env
QUESTIONS = {"ebook": "Can I return an ebook I downloaded?",
             "late": "Can I return a book from two months ago?",
             "where": "Where is my order?",
             "stock": "Is Night Trains in stock?",
             "post": "How much is UK delivery?"}
rid = itertools.count(1)


def ask(cid, kind):
    v, system = current()
    r = llm.messages.create(
        model=MODEL, max_tokens=200, system=system,
        messages=[{"role": "user",
                   "content": f"[{kind}] {QUESTIONS[kind]}"}])
    reply = r.content[0].text
    rec = {"ts": now(), "rid": next(rid), "cid": cid, "kind": kind,
           "prompt": v, "reply": reply}
    with LOG.open("a") as f:
        f.write(json.dumps(rec) + "\n")
    return rec


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        b = json.dumps(ask(body["cid"], body["kind"])).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), Handler).serve_forever()
