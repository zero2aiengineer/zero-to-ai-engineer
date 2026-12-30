"""A local stand-in for the Messages API on 127.0.0.1:8820 (Agents #20).

It never calls a real model. Every reply is a hand-written "example reply"
in the documented response shape: content blocks (text or tool_use),
stop_reason ("tool_use" or "end_turn"), usage. Token counts are example
values only. The reply depends on how many tool results came back so far.
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

RUI = [  # example replies for Rui's refund, one per step
    ("get_order", {"order_id": "BK-1006"}),
    ("search_help", {"query": "return refund physical books"}),
    ("issue_refund", {"order_id": "BK-1006", "amount_gbp": 18.0}),
    "Hi Rui, we have refunded GBP 18.00 for Atlas of Rain "
    "(order BK-1006). It reaches your card within 5 working days.",
]
TYPO = [  # example replies: the email says BK-1O06 (letter O); copied as is
    ("get_order", {"order_id": "BK-1O06"}),
    "Hi Rui, I could not find order BK-1O06. Could you check "
    "the order number? It looks like BK-1006.",
]


def results(msgs):
    n = 0
    for m in msgs:
        if m["role"] == "user" and isinstance(m["content"], list):
            n += sum(b.get("type") == "tool_result" for b in m["content"])
    return n


def pick(body):
    msgs = body["messages"]
    plan = TYPO if "BK-1O06" in msgs[0]["content"] else RUI
    step = plan[results(msgs)]
    if isinstance(step, str):
        return [{"type": "text", "text": step}], "end_turn"
    n = results(msgs) + 1
    return [{"type": "tool_use", "id": f"toolu_ex20_{n}",
             "name": step[0], "input": step[1]}], "tool_use"


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        content, stop = pick(body)
        out = {"id": "msg_stub20", "type": "message", "role": "assistant",
               "model": body["model"], "content": content,
               "stop_reason": stop, "stop_sequence": None,
               "usage": {"input_tokens": 100, "output_tokens": 20}}
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8820), Handler).serve_forever()
