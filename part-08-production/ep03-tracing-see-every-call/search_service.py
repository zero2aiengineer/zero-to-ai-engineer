"""Search service on 127.0.0.1:8832: POST /search {"query": ...}.
It reads the traceparent header and joins the caller's trace."""
import json, os, pathlib, sys, time
from http.server import BaseHTTPRequestHandler, HTTPServer
from opentelemetry.trace import SpanKind
from opentelemetry.propagate import inject, extract
from otel_setup import setup

HELP = pathlib.Path(sys.argv[1])
SKIP_ARCHIVED = os.environ.get("SKIP_ARCHIVED") == "1"
tracer = setup("search", "spans-search.jsonl",
               seed=int(os.environ.get("SEED", "2")))
LOAD_DELAY = 1.2   # made-up delay: pretend the index loads slowly


def load_pages():
    time.sleep(LOAD_DELAY)
    pages = []
    for p in sorted(HELP.glob("*.md")):
        head, body = p.read_text().split("---", 2)[1:]
        meta = dict(l.split(": ", 1)
                    for l in head.strip().splitlines())
        pages.append((meta, body.strip()))
    return pages


def score(query, pages, k=2):
    words = set(query.lower().split())
    hits = []
    for meta, body in pages:
        if meta.get("audience") == "staff":
            continue
        archived = meta.get("status") == "archived"
        if archived and SKIP_ARCHIVED:
            continue
        hits.append((len(words & set(body.lower().split())),
                     meta, body))
    hits.sort(key=lambda h: -h[0])
    return hits[:k]


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        headers = {k.lower(): v for k, v in self.headers.items()}
        ctx = extract(headers)
        with tracer.start_as_current_span(
                "POST /search", context=ctx,
                kind=SpanKind.SERVER) as span:
            n = int(self.headers["content-length"])
            q = json.loads(self.rfile.read(n))["query"]
            with tracer.start_as_current_span("load index"):
                pages = load_pages()
            with tracer.start_as_current_span("score pages") as s:
                hits = score(q, pages)
                s.set_attribute("help.ids",
                                [m["id"] for _, m, _ in hits])
                s.set_attribute("help.archived", sum(
                    m.get("status") == "archived"
                    for _, m, _ in hits))
            out = [{"id": m["id"], "text": b} for _, m, b in hits]
            data = json.dumps(out).encode()
            self.send_response(200)
            self.send_header("content-type", "application/json")
            self.send_header("content-length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8832), Handler).serve_forever()
