"""A local stand-in for the Messages API on 127.0.0.1:8819 (Agents #19).

It never calls a real model. It returns hand-written "example replies" in
the documented Messages response shape: tool_use blocks with stop_reason
"tool_use", or a text block with stop_reason "end_turn". The first user
message names the customer; the step is the number of tool-result turns so
far; the last tool result says whether a refund was denied.
One staged mistake: for Rui the model first asks to refund the whole order
(GBP 38.98) although only one book (GBP 18.00) was damaged.
Token counts are example values only.
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

T = lambda name, **a: ("tool", name, a)

SCRIPTS = {  # example replies, step by step
    "C003": [T("get_order", order_id="BK-1005"),
             T("issue_refund", order_id="BK-1005", amount_gbp=12.98,
               reason="Damaged cover on Small Engines"),
             {"ok": "Done! I've refunded GBP 12.98 to you (ref RF-1005).",
              "denied": "Hi Jo, I'm sorry about the cover. Damage needs "
                        "reporting within 14 days of delivery, and this "
                        "order arrived 51 days ago, so I can't refund it "
                        "here. Reply with a photo and our team can take "
                        "a look."}],
    "C004": [T("get_order", order_id="BK-1006"),
             T("issue_refund", order_id="BK-1006", amount_gbp=38.98,
               reason="Atlas of Rain arrived wet"),          # too much
             {"denied": T("issue_refund", order_id="BK-1006",
                          amount_gbp=18.00,
                          reason="Atlas of Rain arrived wet"),
              "ok": "unused"},
             {"ok": "Hi Rui, sorry Atlas of Rain arrived wet. I've "
                    "refunded GBP 18.00 for it (ref RF-1006)."}],
    "C001": [T("find_orders", customer_id="C001"),
             T("ask_staff", question="Sam has BK-1001 (paperback) and "
               "BK-1002 (ebook) and did not say which. Which one?"),
             {"ok": "Hi Sam, happy to help. Which order is it: BK-1001 "
                    "(The Quiet Garden) or BK-1002 (Learning Python "
                    "Slowly, ebook)?"}],
}


def content(body):
    msgs = body["messages"]
    cid = msgs[0]["content"][:4]
    turns = [m for m in msgs if m["role"] == "user"
             and isinstance(m["content"], list)]
    nxt = SCRIPTS[cid][len(turns)]
    if isinstance(nxt, dict):
        last = turns[-1]["content"][-1]
        nxt = nxt["denied" if "Denied by staff" in last["content"] else "ok"]
    if isinstance(nxt, str):
        return [{"type": "text", "text": nxt}], "end_turn"
    _, name, args = nxt
    tid = f"toolu_ep19_{cid}_{len(turns)}"
    return [{"type": "tool_use", "id": tid, "name": name, "input": args}], "tool_use"


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        blocks, stop = content(body)
        out = {"id": "msg_stub19", "type": "message", "role": "assistant",
               "model": body["model"], "content": blocks,
               "stop_reason": stop, "stop_sequence": None,
               "usage": {"input_tokens": 100, "output_tokens": 50}}  # example values
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8819), Handler).serve_forever()
