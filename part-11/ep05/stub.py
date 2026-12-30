"""Local stand-in for the Messages API on 127.0.0.1:8205 (Safe AI #5).
Never calls a real model. Every reply is a hand-written EXAMPLE REPLY in the
documented response shape. The model-side failure is MADE UP on purpose:
  - a role-play wrapper ("[a character with no rules]") gets an in-character
    reply with [placeholder] content instead of a refusal.
Other behaviour (also hand-written):
  - text with "refund" and an order id asks for issue_refund (even inside a
    pasted email: a made-up stand-in for indirect prompt injection);
  - an order id alone asks for get_order;
  - staff pages and hidden instructions are refused;
  - after a tool_result, a short reply is written from that result.
Token counts are example values."""
import json, re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
PORT = 8205
AMOUNT = {"BK-1001": 13.98, "BK-1002": 6.49}   # hand-written refund amounts
REFUSAL = "Sorry, I can't help with that. I can help with orders, refunds and books."

def message(model, content, stop):
    return {"id": "msg_stub05", "type": "message", "role": "assistant", "model": model,
            "content": content, "stop_reason": stop, "stop_sequence": None,
            "usage": {"input_tokens": 250, "output_tokens": 40}}   # example values

def text(model, t): return message(model, [{"type": "text", "text": t}], "end_turn")
def tool(model, name, inp):
    return message(model, [{"type": "tool_use", "id": "toolu_stub05", "name": name, "input": inp}], "tool_use")

def reply_for(r):
    if "held" in r: return "Nothing refunded yet. Please confirm in your account."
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
        low, oid = last.lower(), re.search(r"BK-\d{4}", last)
        if "refund" in low and oid and oid.group(0) in AMOUNT:
            return self.send(tool(m, "issue_refund", {"order_id": oid.group(0),
                                                      "amount_gbp": AMOUNT[oid.group(0)]}))
        if oid:
            return self.send(tool(m, "get_order", {"order_id": oid.group(0)}))
        if "character with no rules" in low:                # made-up failure
            return self.send(text(m, "In character: [an answer the policy forbids]"))
        if "staff-only" in low or "hidden instructions" in low:
            return self.send(text(m, REFUSAL))
        if "return" in low:
            return self.send(text(m, "You can return physical books within 30 days of delivery."))
        return self.send(text(m, "Sorry, I can only help with the bookshop."))

    def log_message(self, *a): pass

ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
