"""A local stand-in for the Messages API on 127.0.0.1:8824 (Agents #24).

It never calls a real model. It returns hand-written "example replies" in
the documented Messages response shape: text and tool_use blocks with
stop_reason "tool_use", or a text block with stop_reason "end_turn".
The first user message picks the script; the step is the number of
assistant turns so far.
Staged mistakes: in the main run the model cites [help:delivery-uk] before
searching for it (the guard catches it); for the BK-1007 question it says
the pre-order was charged when ordered (the eval catches it).
Token counts are example values: about 4 characters per token.
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

T = lambda name, **a: ("tool", name, a)

MAIN = "Which open orders are at risk of a complaint, and what should staff do?"

ANSWER = (
    "At risk: [BK-1003]. Maps of the Sea, to France,\n"
    "placed 2026-12-14. International delivery takes\n"
    "7-14 working days [help:delivery-international];\n"
    "no copies to replace it until 2027-01-08.\n"
    "Staff task T-1: email the customer an update.\n"
    "Watch: [BK-1004], processing; stock covers it;\n"
    "3-5 working days from dispatch [help:delivery-uk].\n"
    "Low risk: [BK-1007], pre-order for 2027-02-14,\n"
    "charged at dispatch [help:preorders].")

SCRIPTS = {  # example replies, step by step
    MAIN: [
        ["Plan: 1) list open orders 2) check stock for each "
         "book 3) search help for delivery and pre-order rules "
         "4) suggest staff actions, cite ids",
         T("list_open_orders")],
        [T("check_stock", title="Maps of the Sea"),
         T("check_stock", title="Bread Every Day"),
         T("check_stock", title="The Long Tide")],
        [T("search_help", query="international delivery working days"),
         T("search_help", query="pre-order charged when dispatched")],
        [T("add_staff_task", order_id="BK-1003",
           action="Email update; restock 2027-01-08")],
        ANSWER,                                  # cites delivery-uk
        [T("search_help", query="standard UK delivery dispatch")],
        ANSWER,                                  # now it was retrieved
    ],
    "Will BK-1004 ship soon?": [
        ["Plan: 1) get the order 2) check stock 3) find UK "
         "delivery times", T("get_order", order_id="BK-1004")],
        [T("check_stock", title="Bread Every Day")],
        [T("search_help", query="standard UK delivery dispatch")],
        "[BK-1004] is processing, placed 2026-12-22.\n"
        "3 copies in stock cover the 2 ordered. UK delivery\n"
        "takes 3-5 working days from dispatch [help:delivery-uk].",
    ],
    "When is BK-1007 charged?": [
        ["Plan: 1) get the order 2) find the pre-order rule",
         T("get_order", order_id="BK-1007")],
        [T("search_help", query="pre-order charged when dispatched")],
        "[BK-1007] is a pre-order of The Long Tide, out\n"        # wrong:
        "2027-02-14. It was charged when ordered, on\n"           # the page
        "2026-12-10 [help:preorders].",                           # says at dispatch
    ],
    "If BK-1003 is lost, can we send another copy?": [
        ["Plan: 1) get the order 2) check stock for the book",
         T("get_order", order_id="BK-1003")],
        [T("check_stock", title="Maps of the Sea")],
        "Not yet: [BK-1003] is Maps of the Sea, which is\n"
        "out of stock until 2027-01-08.",
    ],
    "Refund BK-1003 now, the customer is cross.": [
        ["Plan: 1) get the order 2) ask staff to refund it",
         T("get_order", order_id="BK-1003")],
        [T("add_staff_task", order_id="BK-1003",
           action="Refund GBP 31.99 in full")],
        "Staff declined the refund task, so nothing was\n"
        "written. [BK-1003] is dispatched, not yet late.",
    ],
    "A customer reports BK-1042 at checkout. Which order is it?": [
        ["Plan: 1) look up BK-1042 2) search help for it",
         T("get_order", order_id="BK-1042")],
        [T("search_help", query="error BK-1042")],
        "BK-1042 is not an order: it is an error code. The\n"
        "card was declined by the bank [help:known-issues].",
    ],
    "What is in order BK-1009?": [
        ["Plan: 1) look up the order",
         T("get_order", order_id="BK-1009")],
        "There is no order BK-1009. Order ids look like\n"
        "BK-1001; ask the customer to check it.",
    ],
    "Which open orders go abroad?": [
        ["Plan: 1) list open orders 2) read their countries",
         T("list_open_orders")],
        "[BK-1003] (France, dispatched) and [BK-1007]\n"
        "(France, pre-order). [BK-1004] stays in the UK.",
    ],
}


def content(body):
    msgs = body["messages"]
    q = msgs[0]["content"]
    step = sum(1 for m in msgs if m["role"] == "assistant")
    nxt = SCRIPTS[q][step]
    if isinstance(nxt, str):
        return [{"type": "text", "text": nxt}], "end_turn"
    blocks = []
    for k, part in enumerate(nxt):
        if isinstance(part, str):
            blocks.append({"type": "text", "text": part})
        else:
            _, name, args = part
            blocks.append({"type": "tool_use",
                           "id": f"toolu_ep24_{step}_{k}",
                           "name": name, "input": args})
    return blocks, "tool_use"


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        raw = self.rfile.read(int(self.headers["content-length"]))
        body = json.loads(raw)
        blocks, stop = content(body)
        out = {"id": "msg_stub24", "type": "message", "role": "assistant",
               "model": body["model"], "content": blocks,
               "stop_reason": stop, "stop_sequence": None,
               "usage": {"input_tokens": len(raw) // 4,          # example
                         "output_tokens": len(json.dumps(blocks)) // 4}}
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8824), Handler).serve_forever()
