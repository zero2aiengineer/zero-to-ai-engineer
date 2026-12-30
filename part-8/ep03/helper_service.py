"""Bookshop Helper on 127.0.0.1:8833: POST /ask {"question": ...}.
One trace per request: retrieval (an HTTP hop to the search service),
two model calls (local stub, example replies) and one tool call."""
import json, sys, time, urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from opentelemetry.trace import SpanKind
from opentelemetry.propagate import inject, extract
from otel_setup import setup
import model_stub

sys.path.insert(0, sys.argv[1])          # the shared shop folder
import shop

tracer = setup("helper", "spans-helper.jsonl", seed=1)
TRACED = True


def retrieve(question):
    with tracer.start_as_current_span(
            "retrieve", kind=SpanKind.CLIENT) as span:
        headers = {"content-type": "application/json"}
        inject(headers)
        body = json.dumps({"query": question}).encode()
        req = urllib.request.Request(
            "http://127.0.0.1:8832/search", body, headers)
        pages = json.loads(urllib.request.urlopen(req).read())
        span.set_attribute("help.ids",
                           [p["id"] for p in pages])
        return pages


def call_model(step, messages):
    with tracer.start_as_current_span(f"model call {step}") as span:
        span.set_attribute("model.stub", True)
        r = model_stub.create(messages, step)
        span.set_attribute("stop_reason", r["stop_reason"])
        return r


def run_tool(name, args):
    with tracer.start_as_current_span(f"tool {name}") as span:
        span.set_attribute("tool.input", json.dumps(args))
        result = shop.get_order(args["order_id"])
        span.set_attribute("order.status", result["status"])
        return result


def answer(question):
    pages = retrieve(question)
    msgs = [{"role": "user", "content": question}]
    r = call_model(1, msgs)
    use = r["content"][0]
    order = run_tool(use["name"], use["input"])
    context = "".join("PAGE:" + p["text"] for p in pages)
    msgs.append({"role": "user", "content":
                 f"{context}\nORDER: {json.dumps(order)}"})
    r = call_model(2, msgs)
    return r["content"][0]["text"]


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        t0 = time.perf_counter()
        n = int(self.headers["content-length"])
        q = json.loads(self.rfile.read(n))["question"]
        with tracer.start_as_current_span(
                "POST /ask", kind=SpanKind.SERVER) as span:
            span.set_attribute("question", q)
            text = answer(q)
        data = json.dumps({"answer": text}).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.end_headers()
        self.wfile.write(data)
        print(f"POST /ask 200 {time.perf_counter() - t0:.2f}s",
              flush=True)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8833), Handler).serve_forever()
