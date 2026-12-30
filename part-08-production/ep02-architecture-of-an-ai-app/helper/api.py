"""HTTP API: auth, validation and JSON, nothing else."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pydantic import BaseModel, Field, ValidationError
import logs, orchestrate

# "token=customer,token=customer", from the environment, never in code
TOKENS = dict(pair.split("=")
              for pair in os.environ["API_TOKENS"].split(","))


class Ask(BaseModel):
    message: str = Field(min_length=1,
                         max_length=500)


def who(headers):
    h = headers.get("Authorization", "")
    token = h.removeprefix("Bearer ")
    return TOKENS.get(token)  # customer id or None


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        rid, t0 = logs.start(), time.perf_counter()
        with logs.span("api", "auth"):
            customer = who(self.headers)
        if customer is None:
            return self.reply(401, {"rid": rid,
                                    "error": "bad token"})
        with logs.span("api", "validate"):
            try:
                n = int(self.headers["content-length"])
                ask = Ask.model_validate_json(self.rfile.read(n))
            except ValidationError as e:
                err = e.errors(include_url=False)[0]["msg"]
                return self.reply(422, {"rid": rid, "error": err})
        out = orchestrate.handle(rid, customer, ask.message)
        out["spans"] = logs.SPANS.get()
        out["total_ms"] = round((time.perf_counter() - t0) * 1000, 1)
        self.reply(200, out)

    def reply(self, code, data):
        body = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8830), Handler).serve_forever()
