"""A local stand-in for the Messages API on 127.0.0.1:8818 (Agents #18).

It never calls a real model. It returns hand-written "example replies" in
the documented Messages response shape: a text block plus a tool_use block
with stop_reason "tool_use", or a text block with stop_reason "end_turn".
The script is picked by how many tool results the request already holds.
Token counts are example values only, not real tokeniser counts.
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

GUARD = ('    if amount_gbp >= o["total_gbp"]:\n'
         '        return {"error": f"Refund {amount_gbp} is more than the '
         'order total {o[\'total_gbp\']}."}\n')
KEEP = '    if "error" in o: return o\n'
FIXED = KEEP + GUARD.replace(">=", ">")

SCRIPT = [  # example replies, one per step
    ("Run the tests first.", "run_tests", {}),
    ("test_full_refund_allowed fails. Read shop.py.",
     "read_file", {"path": "shop.py"}),
    ("The total check blocks the refund. Remove it.",  # the bad edit
     "edit_file", {"path": "shop.py", "old": GUARD, "new": ""}),
    ("Run the tests again.", "run_tests", {}),
    ("Over-total refunds now pass. Restore it with >.",
     "edit_file", {"path": "shop.py", "old": KEEP, "new": FIXED}),
    ("Run the tests again.", "run_tests", {}),
    ("Fixed: issue_refund used >=, so a refund equal to the total was "
     "refused. It now uses >. All 3 tests pass.", None, None),
]


def content(body):
    step = sum(1 for m in body["messages"] if m["role"] == "user"
               and isinstance(m["content"], list))
    text, name, args = SCRIPT[step]
    blocks = [{"type": "text", "text": text}]
    if name is None:
        return blocks, "end_turn"
    blocks.append({"type": "tool_use", "id": f"toolu_ep18_{step}",
                   "name": name, "input": args})
    return blocks, "tool_use"


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        blocks, stop = content(body)
        out = {"id": "msg_stub18", "type": "message", "role": "assistant",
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
    HTTPServer(("127.0.0.1", 8818), Handler).serve_forever()
