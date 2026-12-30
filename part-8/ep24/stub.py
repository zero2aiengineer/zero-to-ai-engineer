"""A local stand-in for the Messages API (Production #24). Port: STUB_PORT.

It never calls a real model. Replies are hand-written "example reply" bodies in
the documented response shape, built by rule from the order data the helper
sends ("Data: {...}"). Token counts are example values.
GET /_count is a test hook: how many model calls the stub has answered.
"""
import json, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def reply(user):
    """Example reply, by hand-written rule (a real model is not this tidy)."""
    data = json.loads(user.split("Data: ", 1)[1].split("\n", 1)[0])
    if not data:
        return "Please ask about an order id, like BK-1001."
    if "error" in data:
        return "I don't know that order. Ids look like BK-1001."
    return f"{data['id']} is {data['status']}."


class Handler(BaseHTTPRequestHandler):
    n = 0

    def send(self, out):
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self.send({"count": Handler.n})

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        Handler.n += 1
        self.send({"id": f"msg_example{Handler.n:04d}", "type": "message",
                   "role": "assistant", "model": body["model"],
                   "content": [{"type": "text",
                                "text": reply(body["messages"][-1]["content"])}],
                   "stop_reason": "end_turn", "stop_sequence": None,
                   "usage": {"input_tokens": 80, "output_tokens": 10}})

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    port = int(os.environ["STUB_PORT"])
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
