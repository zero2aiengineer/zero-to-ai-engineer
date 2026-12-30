"""Bookshop Helper as a small web service, traced with the OpenTelemetry
SDK using the GenAI semantic conventions (Status: Development).

Model calls go to the local stub (stub.py), never a paid API: run.sh sets
ANTHROPIC_BASE_URL=http://127.0.0.1:8805 and a placeholder key.
MODEL: pick a current model ID from the provider's models page.
Keys live in environment variables, never in code.
"""
import json, os, sys, pathlib, sqlite3, threading
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import anthropic
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import (
    SimpleSpanProcessor, ConsoleSpanExporter)
from opentelemetry.sdk.trace.export.in_memory_span_exporter import (
    InMemorySpanExporter)
from opentelemetry.trace import SpanKind

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE / "shared" if (HERE / "shared").exists()
                       else HERE.parent / "shared"))
from shop import get_order, check_stock   # real tool functions

MODEL = os.environ["MODEL"]  # your model ID
client = anthropic.Anthropic()       # key from the environment
CAPTURE = os.environ.get("OTEL_INSTRUMENTATION_GENAI_CAPTURE_CONTENT",
                         "NO_CONTENT").upper()
ON_SPAN = CAPTURE in ("SPAN_ONLY", "SPAN_AND_EVENT")

# --- tracing: spans go to memory (for queries) and, if asked, the console
res = Resource.create({"service.name": "bookshop-helper"})
provider = TracerProvider(resource=res)
memory = InMemorySpanExporter()
provider.add_span_processor(
    SimpleSpanProcessor(memory))
if os.environ.get("CONSOLE"):
    provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter()))
tracer = provider.get_tracer("bookshop.helper")

# --- two prompt versions; v4 adds tone rules and an example (made up)
PROMPTS = {
    "v3": "You are Bookshop Helper. Answer from tool results only. "
          "Be brief.",
    "v4": "You are Bookshop Helper for a small UK bookshop. Answer from "
          "tool results only. Be brief and friendly. Use the customer's "
          "words. If a book is out of stock, give the restock date. "
          "Example: 'Night Trains: 21 in stock.' Never guess an order.",
}


V4_USERS = ("C002", "C004")


def version_for(user):        # half get v4
    return "v4" if user in V4_USERS else "v3"


def tool(name, desc, arg):
    return {"name": name, "description": desc,
            "input_schema": {"type": "object",
                             "properties": {arg: {"type": "string"}},
                             "required": [arg]}}


TOOLS = [tool("get_order", "Look up one order by id.", "order_id"),
         tool("check_stock", "Copies in stock, by title.", "title")]
FUNCS = {"get_order": get_order, "check_stock": check_stock}


def parts(messages):                 # GenAI input-messages shape
    out = []
    for m in messages:
        c = m["content"]
        text = c if isinstance(c, str) else json.dumps(
            c, default=lambda b: b.model_dump())
        out.append({"role": m["role"],
                    "parts": [{"type": "text", "content": text}]})
    return out


def chat(messages, version):
    name = f"chat {MODEL}"
    with tracer.start_as_current_span(
            name, kind=SpanKind.CLIENT) as span:
        span.set_attributes({
            "gen_ai.operation.name": "chat",
            "gen_ai.provider.name": "anthropic",
            "gen_ai.request.model": MODEL,
            "gen_ai.request.max_tokens": 400,
            "gen_ai.prompt.name": "bookshop-helper",
            "gen_ai.prompt.version": version})
        if ON_SPAN:                  # opt-in only: content is sensitive
            span.set_attribute("gen_ai.input.messages", parts(messages))
        r = client.messages.create(
            model=MODEL, max_tokens=400, tools=TOOLS, messages=messages,
            system=[{"type": "text", "text": PROMPTS[version],
                     "cache_control": {"type": "ephemeral"}}])
        u = r.usage
        cr = u.cache_read_input_tokens or 0
        cw = u.cache_creation_input_tokens or 0
        span.set_attributes({
            "gen_ai.response.id": r.id,
            "gen_ai.response.model": r.model,
            "gen_ai.response.finish_reasons": [r.stop_reason],
            "gen_ai.usage.input_tokens":
                u.input_tokens + cr + cw,
            "gen_ai.usage.output_tokens": u.output_tokens})
        if cr:
            span.set_attribute("gen_ai.usage.cache_read.input_tokens", cr)
        if cw:
            span.set_attribute("gen_ai.usage.cache_write.input_tokens", cw)
        return r


def run_tool(b):
    name = f"execute_tool {b.name}"
    with tracer.start_as_current_span(
            name, kind=SpanKind.INTERNAL) as span:
        span.set_attributes({
            "gen_ai.operation.name": "execute_tool",
            "gen_ai.tool.name": b.name,
            "gen_ai.tool.call.id": b.id,
            "gen_ai.tool.type": "function"})
        out = FUNCS[b.name](**b.input)
        if ON_SPAN:
            span.set_attribute("gen_ai.tool.call.arguments", b.input)
        return {"type": "tool_result", "tool_use_id": b.id,
                "content": json.dumps(out)}


def ask(q, user):
    version = version_for(user)
    with tracer.start_as_current_span(
            "POST /ask", kind=SpanKind.SERVER) as span:
        span.set_attributes({"http.request.method": "POST",
                             "http.route": "/ask"})
        messages = [{"role": "user", "content": q}]
        for _ in range(4):                       # step limit
            r = chat(messages, version)
            if r.stop_reason != "tool_use":
                return r.content[0].text, version
            results = [run_tool(b) for b in r.content
                       if b.type == "tool_use"]
            messages += [{"role": "assistant", "content": r.content},
                         {"role": "user", "content": results}]
        return "Sorry, I could not finish that.", version


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        answer, version = ask(body["q"], body["user"])
        data = json.dumps({"answer": answer, "prompt": version}).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


def serve(port=8855):
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


# --- a small query over exported spans
def to_db(spans):
    db = sqlite3.connect(":memory:")
    db.execute("create table spans (name, op, version, day,"
               " tokens_in, tokens_out)")
    for s in spans:
        a = s.attributes
        db.execute("insert into spans values (?,?,?,?,?,?)", (
            s.name, a.get("gen_ai.operation.name"),
            a.get("gen_ai.prompt.version"),
            date.fromtimestamp(s.start_time / 1e9).isoformat(),
            a.get("gen_ai.usage.input_tokens"),
            a.get("gen_ai.usage.output_tokens")))
    return db


SQL = """SELECT version, COUNT(*) AS calls,
       SUM(tokens_in + tokens_out) AS tokens
FROM spans
WHERE op = 'chat' AND day = date('now', 'localtime')
GROUP BY version ORDER BY tokens DESC"""


def post(q, user, port=8855):        # a client of the running service
    import urllib.request
    req = urllib.request.Request(
        f"http://127.0.0.1:{port}/ask",
        data=json.dumps({"q": q, "user": user}).encode(),
        headers={"content-type": "application/json"})
    return json.loads(urllib.request.urlopen(req).read())
