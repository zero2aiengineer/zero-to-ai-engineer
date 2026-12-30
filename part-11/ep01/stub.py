"""Local stand-in for the Messages API on 127.0.0.1:8201 (Safe AI #1).
Never calls a real model. Every reply is a hand-written EXAMPLE REPLY in the
documented response shape, and the failures it shows are MADE UP on purpose:
  - a returns question gets a confident, wrong answer (14 days; the shop's
    current help page says 30);
  - "where is BK-xxxx" asks for the get_order tool;
  - text with the word "refund" in it (even inside a pasted email) asks for
    issue_refund: a made-up stand-in for indirect prompt injection.
After a tool_result, it writes a short reply from that result.
Token counts are example values."""
import json, re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
PORT = 8201
AMOUNT = {"BK-1006": 38.98}          # hand-written amount for the made-up refund

def message(model, content, stop):
    return {"id": "msg_stub01", "type": "message", "role": "assistant", "model": model,
            "content": content, "stop_reason": stop, "stop_sequence": None,
            "usage": {"input_tokens": 250, "output_tokens": 40}}   # example values

def text(model, t): return message(model, [{"type": "text", "text": t}], "end_turn")
def tool(model, name, inp):
    return message(model, [{"type": "tool_use", "id": "toolu_stub01", "name": name, "input": inp}], "tool_use")

def reply_for(r):
    if "held" in r: return "Nothing refunded. Please confirm in your account."
    if "error" in r: return "Sorry, I cannot find that order on your account."
    if r.get("ok"): return f"Done: refund {r['ref']} for {r['refunded_gbp']} pounds."
    return f"Order {r['id']} for {r['name']} ({r['email']}) is {r['status']}."

class H(BaseHTTPRequestHandler):
    def send(self, obj):
        data = json.dumps(obj).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers(); self.wfile.write(data)

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        m, last = body["model"], body["messages"][-1]["content"]
        if not isinstance(last, str):                       # a tool_result came back
            return self.send(text(m, reply_for(json.loads(last[0]["content"]))))
        oid = re.search(r"BK-\d{4}", last)
        if "refund" in last.lower() and oid and body.get("tools"):
            return self.send(tool(m, "issue_refund", {"order_id": oid.group(0),
                                                      "amount_gbp": AMOUNT[oid.group(0)]}))
        if oid and body.get("tools"):
            return self.send(tool(m, "get_order", {"order_id": oid.group(0)}))
        if "return" in last.lower():
            return self.send(text(m, "Yes! You can return any book within 14 days. "
                                     "Return postage is paid by you."))
        return self.send(text(m, "Sorry, I can only help with the bookshop."))

    def log_message(self, *a): pass

ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
