"""Bookshop Helper with guardrails: input gate, model, output gate."""
import itertools, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import anthropic
from pydantic import ValidationError
import guard

MODEL = os.environ["MODEL"]          # pick a current model ID
client = anthropic.Anthropic()        # key + base URL from env
TOKENS = dict(p.split("=") for p in os.environ["API_TOKENS"].split(","))
RIDS = itertools.count(1)
CALLS = {"model": 0}
SYSTEM = ("You are Bookshop Helper. Answer only shop questions. "
          'Reply as JSON: {"answer": str, "sources": [str]}.')


def call_model(text):
    CALLS["model"] += 1
    msg = client.messages.create(model=MODEL, max_tokens=400,
        system=SYSTEM, messages=[{"role": "user", "content": text}])
    return msg.content[0].text


def log(**kv):
    with open("guard.log", "a") as f:
        f.write(json.dumps(kv) + "\n")


def handle(rid, customer, message):
    why = guard.check_input(message)              # input gate
    if why:
        log(rid=rid, gate="input", check=why, model_calls=CALLS["model"])
        return {"rid": rid, "blocked": why, "reply": guard.FALLBACK}
    raw = call_model(guard.redact(message))       # model
    reply, why = guard.check_output(raw, customer)  # output gate
    if why:
        log(rid=rid, gate="output", check=why, model_calls=CALLS["model"])
        return {"rid": rid, "blocked": why, "reply": guard.FALLBACK}
    log(rid=rid, gate="none", check="passed", model_calls=CALLS["model"])
    return {"rid": rid, "blocked": None, "reply": reply.answer,
            "html": guard.render(reply.answer)}


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        rid = f"req_{next(RIDS):04d}"
        token = self.headers.get("Authorization", "").removeprefix("Bearer ")
        customer = TOKENS.get(token)
        if customer is None:
            return self.reply(401, {"rid": rid, "error": "bad token"})
        body = self.rfile.read(int(self.headers["content-length"]))
        try:
            ask = guard.Ask.model_validate_json(body)
        except ValidationError as e:
            err = e.errors(include_url=False)[0]["msg"]
            log(rid=rid, gate="input", check="length",
                model_calls=CALLS["model"])
            return self.reply(422, {"rid": rid, "error": err})
        if self.path == "/ask-raw":                 # no guardrails
            return self.reply(200, {"rid": rid,
                                    "reply": call_model(ask.message)})
        self.reply(200, handle(rid, customer, ask.message))

    def do_GET(self):
        self.reply(200, CALLS)

    def reply(self, code, data):
        b = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8966), Handler).serve_forever()
