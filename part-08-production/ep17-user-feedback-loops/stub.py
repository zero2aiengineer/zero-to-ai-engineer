"""A local stand-in for the Messages API on 127.0.0.1:8977 (Production #17).
It never calls a real model. It returns a hand-written "example reply" in the
documented Messages response shape. Token counts are EXAMPLE VALUES.
The prompt version is read from the system prompt, e.g. "[prompt help-v3]"."""
import json, re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

OLD = ("You can send books back within 14 days. "
       "Return postage is paid by you.")       # the archived 2025 policy
RULES = [  # (pattern, example reply), first match wins
    (r"damaged|wrong item", "Sorry! We send a replacement free of charge."),
    (r"ebook", "Ebooks cannot be returned once downloaded."),
    (r"refund", "Refunds arrive within 5 working days of your return reaching us."),
    (r"send .*back|send back", "RETURN"),
    (r"return", "RETURN"),
    (r"france|abroad|international", "International delivery takes 7-14 working days."),
    (r"express", "Order before 2 pm and express arrives the next working day."),
    (r"free|cost", "UK delivery is free on orders over GBP 25."),
    (r"deliver|arrive|long", "UK delivery takes 3-5 working days from dispatch."),
    (r"cancel", "You can cancel until your order is dispatched."),
    (r"where is|order", "Please give me your order number, e.g. BK-1001."),
    (r"person|human|agent", "I can pass you to our team (8 am to 8 pm)."),
]
NEW = ("You can return physical books within 30 days. "
       "Print a free returns label from your account.")
N = {"n": 0}


def reply_for(version, text):
    t = text.lower()
    for pat, r in RULES:
        if re.search(pat, t):
            if r != "RETURN":
                return r
            # help-v3's bug: "send back" questions get the archived policy
            if version == "help-v3" and re.search(r"send .*back|send back", t):
                return OLD
            return NEW
    return "I can help with orders, delivery and returns."


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        N["n"] += 1
        v = re.search(r"\[prompt (\S+)\]", body["system"]).group(1)
        text = reply_for(v, body["messages"][-1]["content"])
        data = {"id": f"msg_stub_{N['n']:04d}", "type": "message",
                "role": "assistant", "model": body["model"],
                "content": [{"type": "text", "text": text}],
                "stop_reason": "end_turn", "stop_sequence": None,
                "usage": {"input_tokens": 420, "output_tokens": 30}}  # example values
        b = json.dumps(data).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("request-id", f"req_stub_{N['n']:04d}")
        self.send_header("content-length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8977), Handler).serve_forever()
