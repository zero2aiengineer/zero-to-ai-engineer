"""A local stand-in for the Messages API on 127.0.0.1:8831 (Production #2).

It never calls a real model. It returns hand-written "example replies" in
the documented Messages response shape. Made-up behaviour, labelled:
- every reply waits 150 ms (made-up latency);
- the very first request it receives gets a made-up 529 overloaded_error,
  so the SDK's retry can be seen. Token counts are example values.
"""
import json, re, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SEEN = {"n": 0}


def tool_results(messages):
    out = []
    for m in messages:
        if m["role"] == "user" and isinstance(m["content"], list):
            out += [json.loads(b["content"]) for b in m["content"]
                    if b.get("type") == "tool_result"]
    return out


def example_reply(body):
    q = body["messages"][0]["content"]
    seen = tool_results(body["messages"])
    m = re.search(r"BK-\d{4}", q)
    if m and not seen:
        return "tool_use", [{"type": "tool_use", "id": "toolu_ep02_01",
                             "name": "get_order",
                             "input": {"order_id": m.group()}}]
    if seen and "error" not in seen[0]:
        o = seen[0]
        days = "7-14" if "7-14 working days" in body["system"] else "?"
        t = (f"{o['id']} ({o['items'][0]['title']}) has been "
             f"{o['status']}. International delivery takes "
             f"{days} working days.")
    elif seen:
        t = "Sorry, I can't find that order on your account."
    else:
        t = "Sorry, the help pages don't cover that."
    return "end_turn", [{"type": "text", "text": t}]


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        SEEN["n"] += 1
        n = SEEN["n"]
        time.sleep(0.150)                      # made-up latency
        if n == 1:                             # made-up overload
            return self.send(529, {"type": "error", "error": {
                "type": "overloaded_error", "message": "Overloaded"},
                "request_id": f"req_stub_{n:04d}"}, n)
        stop, content = example_reply(body)
        self.send(200, {"id": f"msg_stub_{n:04d}", "type": "message",
                        "role": "assistant", "model": body["model"],
                        "content": content, "stop_reason": stop,
                        "stop_sequence": None,
                        "usage": {"input_tokens": 300, "output_tokens": 30}}, n)

    def send(self, code, data, n):
        b = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("content-type", "application/json")
        self.send_header("request-id", f"req_stub_{n:04d}")
        self.send_header("content-length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8831), Handler).serve_forever()
