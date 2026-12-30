"""A local stand-in for the Messages API on 127.0.0.1:18717.

It never calls a real model. It returns hand-written "example replies"
in the documented response shape (id, type, role, model, content,
stop_reason, stop_sequence, usage). Token counts are example values:
one word = one "token" here, which is NOT how real tokenisers count.
It also prints which keys of output_config each request carried, so we
can see what the SDK sent.
"""
import json, sys
from http.server import BaseHTTPRequestHandler, HTTPServer

PANTRY_JSON = ('{"lines": [{"item": "eggs", "qty": 12, "usd": 3.2}, '
               '{"item": "milk", "qty": 2, "usd": 1.1}, '
               '{"item": "rice", "qty": 1, "usd": 4.5}]}')
EGGS_JSON = '{"item": "eggs", "qty": 12, "usd": 3.2}'


def pick(body):
    text = body["messages"][-1]["content"]
    fmt = (body.get("output_config") or {}).get("format")
    if fmt:  # a schema was sent: reply with JSON in that shape
        props = fmt["schema"].get("properties", {})
        return PANTRY_JSON if "lines" in props else EGGS_JSON
    if "as JSON" in text and "keys" in text:
        return '{"name": "eggs", "price": "3.20 USD"}'
    if "as JSON" in text:
        return "Sure! Here is the eggs line:\n" + EGGS_JSON
    return "I am not sure what you would like."


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        oc = body.get("output_config")
        if oc:
            print("STUB got output_config.format:", json.dumps(oc["format"]),
                  file=sys.stderr, flush=True)
        words = pick(body).split(" ")
        stop = "end_turn"
        if len(words) > body["max_tokens"]:
            words, stop = words[: body["max_tokens"]], "max_tokens"
        out = {
            "id": "msg_stub07",
            "type": "message",
            "role": "assistant",
            "model": body["model"],
            "content": [{"type": "text", "text": " ".join(words)}],
            "stop_reason": stop,
            "stop_sequence": None,
            "usage": {"input_tokens": len(body["messages"][-1]["content"].split()),
                      "output_tokens": len(words)},
        }
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 18717), Handler).serve_forever()
