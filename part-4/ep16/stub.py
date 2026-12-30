"""A local stand-in for the Messages API on 127.0.0.1:18416.

It never calls a real model. POST /_plan sets the next replies, e.g.
["429", "529", "200"]; "429:2" adds a retry-after: 2 header and
"slow" waits 2 s before answering. When the plan is empty it answers 200.
Error bodies follow the documented shape (type, error.type,
error.message, request_id) and every response has a request-id header.
GET /_hits returns how many /v1/messages calls arrived.
Replies are hand-written "example replies"; token counts are examples.
"""
import json, time
from http.server import BaseHTTPRequestHandler, HTTPServer

PORT = 18416
TYPES = {400: "invalid_request_error", 401: "authentication_error",
         429: "rate_limit_error", 500: "api_error",
         529: "overloaded_error"}
# made-up messages; the real API words them its own way
MESSAGES = {400: "Invalid request", 401: "Invalid API key",
            429: "Rate limit exceeded", 500: "Internal server error",
            529: "Overloaded"}
state = {"plan": [], "hits": 0}


class Handler(BaseHTTPRequestHandler):
    def send(self, code, obj, headers=()):
        data = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        for k, v in headers:
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self.send(200, {"hits": state["hits"]})

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        if self.path == "/_plan":
            state["plan"], state["hits"] = list(body), 0
            return self.send(200, {"ok": True})
        state["hits"] += 1
        rid = f"req_stub{state['hits']:02d}"
        step = state["plan"].pop(0) if state["plan"] else "200"
        if step == "slow":
            time.sleep(2)
            step = "200"
        code, _, wait = step.partition(":")
        code = int(code)
        hdrs = [("request-id", rid)]
        if code != 200:
            if wait:
                hdrs.append(("retry-after", wait))
            err = {"type": "error",
                   "error": {"type": TYPES[code], "message": MESSAGES[code]},
                   "request_id": rid}
            return self.send(code, err, hdrs)
        out = {"id": "msg_stub01", "type": "message", "role": "assistant",
               "model": body["model"],
               "content": [{"type": "text", "text": "You have 12 eggs."}],
               "stop_reason": "end_turn", "stop_sequence": None,
               "usage": {"input_tokens": 30, "output_tokens": 5}}
        self.send(200, out, hdrs)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
