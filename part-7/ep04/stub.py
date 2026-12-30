"""A local stand-in for the Messages API on 127.0.0.1:8804.

It never calls a real model. Every reply is a hand-written "example reply"
in the documented response shape: content blocks (text or tool_use),
stop_reason ("tool_use" or "end_turn"), usage. Token counts are example
values (one word of JSON = one "token"), NOT how real tokenisers count.

Which reply it gives depends only on which tool it was offered and on
the tool results so far: with the vague tool it guesses argument names
and gives up; with the clear tool it first passes the customer's "1004"
as typed, reads the error, and fixes it.
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer


def text(t):
    return [{"type": "text", "text": t}], "end_turn"


def use(n, name, args):
    return [{"type": "tool_use", "id": f"toolu_ex{n:02d}",
             "name": name, "input": args}], "tool_use"


def results(msgs):
    out = []
    for m in msgs:
        if m["role"] == "user" and isinstance(m["content"], list):
            out += [b for b in m["content"] if b.get("type") == "tool_result"]
    return out


def pick(body):
    names = [t["name"] for t in body.get("tools", [])]
    done = results(body["messages"])
    if names == ["lookup"]:                 # no description: it guesses
        guesses = [{"q": "1004"}, {"id": "BK-1004"}]
        if len(done) < len(guesses):
            return use(len(done) + 1, "lookup", guesses[len(done)])
        return text("Sorry, I could not look up order 1004.")
    if names == ["get_order_status"]:
        if not done:                        # passes the id as typed
            return use(1, "get_order_status", {"order_id": "1004"})
        last = done[-1]
        if last.get("is_error"):            # the error says how to fix it
            return use(len(done) + 1, "get_order_status",
                       {"order_id": "BK-1004"})
        o = json.loads(last["content"])
        return text(f"{o['order_id']} is {o['status']}: {o['items'][0]}.")
    return text("I am not sure what you would like.")


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        content, stop = pick(body)
        data = json.dumps({
            "id": "msg_stub04", "type": "message", "role": "assistant",
            "model": body["model"], "content": content,
            "stop_reason": stop, "stop_sequence": None,
            "usage": {"input_tokens": len(json.dumps(body["messages"]).split()),
                      "output_tokens": len(json.dumps(content).split())},
        }).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8804), Handler).serve_forever()
