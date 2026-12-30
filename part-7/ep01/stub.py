"""A local stand-in for the Messages API on 127.0.0.1:8801.

It never calls a real model. It returns hand-written "example replies"
in the documented response shape: content blocks (text or tool_use),
stop_reason ("end_turn" or "tool_use"), usage. Token counts are example
values (one word = one "token"), NOT how real tokenisers count.
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer


def text(t):
    return [{"type": "text", "text": t}], "end_turn"


def call(order_id, n):
    return [{"type": "tool_use", "id": f"toolu_ex{n}", "name": "get_order",
             "input": {"order_id": order_id}}], "tool_use"


def first_text(msg):
    c = msg["content"]
    return c if isinstance(c, str) else " ".join(
        b.get("text", "") for b in c if b.get("type") == "text")


def pick(body):
    msgs = body["messages"]
    q = first_text(msgs[0])
    done = sum(1 for m in msgs if m["role"] == "assistant")  # tool calls so far
    tools = bool(body.get("tools"))
    if "Refunds reach" in q:                    # RAG bot, help page pasted in
        return text("Refunds reach your original payment\n"
                    "method within 5 working days of your\n"
                    "return arriving at our warehouse.")
    if "Order data:" in q:                      # fixed workflow
        return text("Your order BK-1003, Maps of the Sea,\n"
                    "has been dispatched (international).")
    if "all my orders" in q:                    # a model that never stops
        return call(f"BK-100{done + 1}", done + 1)
    if "BK-1003" in q and "BK-1007" in q and tools:
        if done == 0:
            return call("BK-1003", 1)
        if done == 1:
            return call("BK-1007", 2)
        return text("BK-1003 has been dispatched.\n"
                    "BK-1007 is a pre-order: out 2027-02-14.")
    if "BK-1003" in q and tools:
        if done == 0:
            return call("BK-1003", 1)
        return text("Your order BK-1003, Maps of the Sea,\n"
                    "has been dispatched (international).")
    if "BK-1003" in q:                          # no tools: it cannot look
        return text("Sorry, I can't look up orders.\n"
                    "Please contact our support team.")
    return text("I am not sure what you would like.")


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        content, stop = pick(body)
        out = {
            "id": "msg_stub01", "type": "message", "role": "assistant",
            "model": body["model"], "content": content,
            "stop_reason": stop, "stop_sequence": None,
            "usage": {"input_tokens": len(json.dumps(body["messages"]).split()),
                      "output_tokens": len(json.dumps(content).split())},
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
    HTTPServer(("127.0.0.1", 8801), Handler).serve_forever()
