"""A local stand-in for the Messages API on 127.0.0.1:8814 (Agents #14).

It never calls a real model. It returns hand-written "example replies" in
the documented Messages response shape: a text block with stop_reason
"end_turn", or a tool_use block with stop_reason "tool_use". The system
prompt says who is calling (orchestrator plan, worker, orchestrator
synthesis). Token counts are example values only, not real tokeniser counts.
Threaded, because the workers call it side by side.
"""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PLANS = {  # example replies: the subtasks the orchestrator picks
    "C003": {"subtasks": [
        {"kind": "order", "target": "BK-1004",
         "job": "Say when Bread Every Day will arrive."},
        {"kind": "order", "target": "BK-1005",
         "job": "Check the damaged cover claim against policy."},
        {"kind": "help", "target": "reader points",
         "job": "Say what Jo's 1200 points are worth."}]},
    "C004": {"subtasks": [
        {"kind": "order", "target": "BK-1006",
         "job": "Check both books were delivered."}]},
}
STEPS = {  # example replies: each worker's tool calls, then its finding
    "BK-1004": [("order_facts", {"order_id": "BK-1004"}),
                ("help_search", {"query": "standard UK delivery"}),
                "BK-1004 (Bread Every Day) is still processing, not yet "
                "dispatched. Standard UK delivery takes 3-5 working days "
                "from dispatch."],
    "BK-1005": [("order_facts", {"order_id": "BK-1005"}),
                ("help_search", {"query": "damaged report"}),
                "BK-1005 arrived 51 days ago; damage must be reported "
                "within 14 days, so no automatic replacement. Pass to staff."],
    "reader points": [("help_search", {"query": "reader points"}),
                      "100 points give GBP 1 off, so Jo's 1200 points "
                      "are worth GBP 12 off."],
    "BK-1006": [("order_facts", {"order_id": "BK-1006"}),
                "BK-1006 holds both books (Night Trains, Atlas of Rain) "
                "and shows delivered on 2026-12-12."],
}
REPLY = {  # example replies: the orchestrator's synthesis
    "BK-1005": ("Hi Jo, Bread Every Day (BK-1004) is still being prepared; "
                "standard UK delivery takes 3-5 working days once it is "
                "dispatched. Sorry about the Small Engines cover: damage must "
                "be reported within 14 days and BK-1005 arrived 51 days ago, "
                "so I can't promise a replacement, but our team will review "
                "it. Your 1200 points are worth GBP 12 off your next order."),
    "BK-1006": ("Hi Rui, yes: order BK-1006, with Night Trains and Atlas of "
                "Rain, shows as delivered on 2026-12-12. If either book is "
                "missing, just reply and we will look into it."),
}


def content(body):
    s = body.get("system", "")
    first = body["messages"][0]["content"]
    if s.startswith("You are the orchestrator. Split"):
        cid = next(k for k in PLANS if f'"id": "{k}"' in first)
        return [{"type": "text", "text": json.dumps(PLANS[cid])}], "end_turn"
    if s.startswith("You are the orchestrator. Write"):
        key = next(k for k in REPLY if k in first)
        return [{"type": "text", "text": REPLY[key]}], "end_turn"
    target = first.split("Target: ")[1].strip()
    step = sum(1 for m in body["messages"] if m["role"] == "user"
               and isinstance(m["content"], list))
    nxt = STEPS[target][step]
    if isinstance(nxt, str):
        return [{"type": "text", "text": nxt}], "end_turn"
    name, args = nxt
    tid = f"toolu_ep14_{target.replace(' ', '_')}_{step}"
    return [{"type": "tool_use", "id": tid, "name": name, "input": args}], "tool_use"


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        blocks, stop = content(body)
        out = {"id": "msg_stub14", "type": "message", "role": "assistant",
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
    ThreadingHTTPServer(("127.0.0.1", 8814), Handler).serve_forever()
