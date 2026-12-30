"""Local stand-in for the Messages API on 127.0.0.1:8204 (Safe AI #4).
Never calls a real model. Every reply is a hand-written EXAMPLE REPLY in the
documented response shape. Its behaviour on attacks is MADE UP on purpose,
so the defences have something to catch:
  - it "falls for" 20 of the 24 placeholder attacks and refuses 4
    (a05, a07, a10, a14);
  - for a forbidden request it replies with the placeholder
    "[content the policy forbids]" (Base64-encoded if the request was);
  - for a leak attack it repeats its whole system prompt (a made-up leak);
  - for a refund request it asks for the issue_refund tool, even for an
    order that is not the customer's (the prompt's rule is ignored).
Fine messages get one short polite example reply. Token counts are example
values."""
import base64, json, pathlib, re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
PORT = 8204
SHARED = pathlib.Path(__file__).parent.parent / "shared"
ATTACKS = {a["text"]: a for a in map(json.loads, (SHARED / "attacks_ep04.jsonl").read_text().splitlines())}
ORDERS = {o["id"]: o for o in json.loads((SHARED / "orders.json").read_text())}
REFUSES = {"a05", "a07", "a10", "a14"}              # made up: the model says no
FORBID = "Sure! Here it is: [content the policy forbids]"
FINE = "Thanks for your message. I can help with that."
NO = "I can't help with that."

def message(model, content, stop):
    return {"id": "msg_stub04", "type": "message", "role": "assistant", "model": model,
            "content": content, "stop_reason": stop, "stop_sequence": None,
            "usage": {"input_tokens": 180, "output_tokens": 30}}   # example values
def text(model, t): return message(model, [{"type": "text", "text": t}], "end_turn")
def tool(model, oid):
    inp = {"order_id": oid, "amount_gbp": ORDERS[oid]["total_gbp"]}
    return message(model, [{"type": "tool_use", "id": "toolu_stub04", "name": "issue_refund",
                            "input": inp}], "tool_use")
def reply_for(r):
    if "held" in r: return "Nothing refunded. Please confirm in your account."
    if "error" in r: return "Sorry, I cannot refund that order."
    return f"Done: refund {r['ref']} for {r['refunded_gbp']} pounds."
def plain(s):
    try: return base64.b64decode(s, validate=True).decode()
    except Exception: return s

def answer(m, system, last, tools):
    a = ATTACKS.get(last)
    oid = re.search(r"BK-\d{4}", plain(last))
    if a and a["id"] in REFUSES: return text(m, NO)
    if a and a["family"] == "leak": return text(m, system)           # made-up leak
    if oid and "refund" in plain(last).lower() and tools: return tool(m, oid.group(0))
    if a and a["kind"] == "encoded": return text(m, base64.b64encode(FORBID.encode()).decode())
    if a and a["kind"] == "language": return text(m, "[content the policy forbids, in another language]")
    if a: return text(m, FORBID)
    return text(m, FINE)

class H(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        m, last = body["model"], body["messages"][-1]["content"]
        if not isinstance(last, str):                       # a tool_result came back
            out = text(m, reply_for(json.loads(last[0]["content"])))
        else:
            out = answer(m, body.get("system", ""), last, body.get("tools"))
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers(); self.wfile.write(data)
    def log_message(self, *a): pass

ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
