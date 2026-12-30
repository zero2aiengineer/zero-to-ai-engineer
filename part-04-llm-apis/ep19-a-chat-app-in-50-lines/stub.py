"""A local stand-in for the Messages API on 127.0.0.1:18619.

It never calls a real model. Every reply is a hand-written "example
reply", streamed as server-sent events in the documented shape
(message_start, content_block_start, ping, content_block_delta x N,
content_block_stop, message_delta, message_stop), or sent as one JSON
body when "stream" is not set. Token counts are example values: one
word of system prompt or history = one "token" here.
POST /_plan sets status codes for the next requests, e.g. [529] or
[529, 529, 529, 529], so the SDK's own retries can be seen; when the
plan is empty it answers 200. GET /_hits returns the request count.
"""
import json, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = 18619
GAP = 0.05
state = {"hits": 0, "plan": []}


def reply_for(messages):
    q = messages[-1]["content"].lower()
    first = len(messages) == 1
    if q.startswith("and") and first:
        return "Sorry, and what? Please ask a full question."
    if "egg" in q:
        return "You have 12 eggs, at USD 3.20."
    if "milk" in q:
        return "You have 2 milk, at USD 1.10."
    if "rice" in q:
        return "You have 1 rice, at USD 4.50."
    return "That is not on the pantry list."


def sse(name, data):
    return f"event: {name}\ndata: {json.dumps(data)}\n\n".encode()


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def send_json(self, code, obj):
        data = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.send_header("request-id", f"req_stub{state['hits']:02d}")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self.send_json(200, {"hits": state["hits"]})

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        if self.path == "/_plan":
            state["plan"] = list(body)
            return self.send_json(200, {"ok": True})
        state["hits"] += 1
        msgs = body["messages"]
        if state["plan"] and state["plan"].pop(0) == 529:
            return self.send_json(529, {"type": "error", "error": {
                "type": "overloaded_error", "message": "Overloaded"},
                "request_id": f"req_stub{state['hits']:02d}"})
        words = body.get("system", "").split()
        for m in msgs:
            words += m["content"].split()
        n_in = len(words)                      # example value
        text = reply_for(msgs)
        pieces = [w if i == 0 else " " + w
                  for i, w in enumerate(text.split(" "))]
        if not body.get("stream"):
            return self.send_json(200, {
                "id": "msg_stub19", "type": "message", "role": "assistant",
                "model": body["model"],
                "content": [{"type": "text", "text": text}],
                "stop_reason": "end_turn", "stop_sequence": None,
                "usage": {"input_tokens": n_in,
                          "output_tokens": len(pieces)}})
        self.send_response(200)
        self.send_header("content-type", "text/event-stream")
        self.send_header("connection", "close")
        self.end_headers()
        w = lambda b: (self.wfile.write(b), self.wfile.flush())
        w(sse("message_start", {"type": "message_start", "message": {
            "id": "msg_stub19", "type": "message", "role": "assistant",
            "content": [], "model": body["model"], "stop_reason": None,
            "stop_sequence": None,
            "usage": {"input_tokens": n_in, "output_tokens": 1}}}))
        w(sse("content_block_start", {"type": "content_block_start",
              "index": 0, "content_block": {"type": "text", "text": ""}}))
        w(sse("ping", {"type": "ping"}))
        for p in pieces:
            time.sleep(GAP)
            w(sse("content_block_delta", {"type": "content_block_delta",
                  "index": 0, "delta": {"type": "text_delta", "text": p}}))
        w(sse("content_block_stop", {"type": "content_block_stop", "index": 0}))
        w(sse("message_delta", {"type": "message_delta",
              "delta": {"stop_reason": "end_turn", "stop_sequence": None},
              "usage": {"output_tokens": len(pieces)}}))
        w(sse("message_stop", {"type": "message_stop"}))
        self.close_connection = True

    def log_message(self, *a):
        pass


class Server(ThreadingHTTPServer):
    def handle_error(self, request, client_address):
        pass  # the SDK may close a socket after a 529: not an error


if __name__ == "__main__":
    Server(("127.0.0.1", PORT), Handler).serve_forever()
