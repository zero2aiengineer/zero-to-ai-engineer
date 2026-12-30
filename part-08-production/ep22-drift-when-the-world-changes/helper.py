"""Bookshop Helper on 127.0.0.1:8962 (Production #22).
POST /ask {question} -> {reply, topic, pages, model, index_built}.
It answers from a JSON index of help pages built on a given date (INDEX),
and logs the model id that each response reports."""
import json, logging, os, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import anthropic
from pages import search
from topics import topic_of

PORT = 8962
logging.basicConfig(format="%(levelname)s %(message)s", level=logging.INFO)
log = logging.getLogger("helper")
client = anthropic.Anthropic()            # key + base URL from env
MODEL = os.environ["MODEL"]               # pick a current model ID
IDX = json.load(open(os.environ["INDEX"]))


def ask(question):
    hits = search(IDX, question)
    context = "\n".join(IDX["pages"][p]["text"] for p in hits)
    resp = client.messages.create(model=MODEL, max_tokens=300,
        system="Bookshop Helper. Answer from these help pages:\n" + context,
        messages=[{"role": "user", "content": question}])
    out = {"reply": resp.content[0].text, "topic": topic_of(question),
           "pages": hits, "model": resp.model, "index_built": IDX["built"]}
    log.info("model=%s index=%s pages=%s", resp.model, IDX["built"], hits)
    return out


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        b = json.dumps(ask(body["question"])).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    log.info("helper on 127.0.0.1:%d MODEL=%s index=%s", PORT, MODEL, IDX["built"])
    HTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
