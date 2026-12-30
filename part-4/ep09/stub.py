"""A local stand-in for the Messages API on 127.0.0.1:18937.

It never calls a real model. It returns one hand-written "example reply",
either as one JSON body or, when the request has "stream": true, as
server-sent events in the documented shape (message_start,
content_block_start, ping, content_block_delta x N, content_block_stop,
message_delta, message_stop). Each text piece waits 0.5 s, so the whole
reply takes about 6 s either way. Token counts are example values: one
piece = one "token" here. A question containing "busy" gets an
overloaded_error event after three pieces.
"""
import json, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PIECES = ["Ome", "lette", ",", " rice", " pud", "ding", ",",
          " egg", " fr", "ied", " rice", "."]
GAP = 0.5


def sse(name, data):
    return f"event: {name}\ndata: {json.dumps(data)}\n\n".encode()


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        text_in = body["messages"][-1]["content"]
        n_in = len(text_in.split())
        if not body.get("stream"):
            time.sleep(GAP * len(PIECES))
            out = {"id": "msg_stub09", "type": "message", "role": "assistant",
                   "model": body["model"],
                   "content": [{"type": "text", "text": "".join(PIECES)}],
                   "stop_reason": "end_turn", "stop_sequence": None,
                   "usage": {"input_tokens": n_in, "output_tokens": len(PIECES)}}
            data = json.dumps(out).encode()
            self.send_response(200)
            self.send_header("content-type", "application/json")
            self.send_header("content-length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        self.send_response(200)
        self.send_header("content-type", "text/event-stream")
        self.send_header("connection", "close")
        self.end_headers()
        w = lambda b: (self.wfile.write(b), self.wfile.flush())
        w(sse("message_start", {"type": "message_start", "message": {
            "id": "msg_stub09", "type": "message", "role": "assistant",
            "content": [], "model": body["model"], "stop_reason": None,
            "stop_sequence": None,
            "usage": {"input_tokens": n_in, "output_tokens": 1}}}))
        w(sse("content_block_start", {"type": "content_block_start", "index": 0,
              "content_block": {"type": "text", "text": ""}}))
        w(sse("ping", {"type": "ping"}))
        for i, p in enumerate(PIECES):
            time.sleep(GAP)
            if "busy" in text_in and i == 3:
                w(sse("error", {"type": "error", "error": {
                    "type": "overloaded_error", "message": "Overloaded"}}))
                self.close_connection = True
                return
            w(sse("content_block_delta", {"type": "content_block_delta", "index": 0,
                  "delta": {"type": "text_delta", "text": p}}))
        w(sse("content_block_stop", {"type": "content_block_stop", "index": 0}))
        w(sse("message_delta", {"type": "message_delta",
              "delta": {"stop_reason": "end_turn", "stop_sequence": None},
              "usage": {"output_tokens": len(PIECES)}}))
        w(sse("message_stop", {"type": "message_stop"}))
        self.close_connection = True

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 18937), Handler).serve_forever()
