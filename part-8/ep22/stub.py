"""A local stand-in for the Messages API on 127.0.0.1:8961 (Production #22).
It never calls a real model. Two made-up "models" answer with hand-written
EXAMPLE REPLIES in the documented Messages response shape. Token counts are
EXAMPLE VALUES. Facts like the free-delivery threshold are read from the
help text the helper puts in the system prompt, so a stale index gives a
stale answer."""
import json, re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = 8961
SAME = [  # (pattern, example reply) for both stub models, first match wins
    (r"damaged|wrong item", "Sorry! We send a replacement free of charge."),
    (r"ebook", "Ebooks cannot be returned once downloaded."),
    (r"refund", "Refunds arrive within 5 working days of your return reaching us."),
    (r"return|send .*back", "You can return physical books within 30 days."),
    (r"express", "Order before 2 pm and express arrives the next working day."),
    (r"where is|track", "Please give me your order number, e.g. BK-1001."),
]
MODEL_A = [
    (r"france|abroad|international", "International delivery takes 7-14 working days."),
    (r"cancel", "You can cancel until your order is dispatched."),
]
MODEL_B = [  # the other stub model: two answers drift from the help pages
    (r"france|abroad|international", "Delivery to Europe takes about 5 working days."),
    (r"cancel", "You can cancel within 14 days of ordering."),
]


def reply_for(model, system, text):
    t = text.lower()
    if "audiobook" in t:
        m = re.search(r"We now sell audiobooks\. ([^.]+\.)", system)
        return ("Yes! " + m.group(1)) if m else "I can help with orders, delivery and returns."
    if re.search(r"\bfree\b|cost|charge", t):
        m = re.search(r"free on UK orders over (GBP \d+)", system)
        return f"UK delivery is free on orders over {m.group(1)}." if m else "Please check our delivery page."
    rules = (MODEL_B if model == "stub-model-b" else MODEL_A) + SAME
    for pat, r in rules:
        if re.search(pat, t):
            return r
    if re.search(r"deliver|arrive|long", t):
        return "UK delivery takes 3-5 working days from dispatch."
    return "I can help with orders, delivery and returns."


N = {"n": 0}


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        N["n"] += 1
        text = reply_for(body["model"], body.get("system", ""), body["messages"][-1]["content"])
        data = {"id": f"msg_stub_{N['n']:04d}", "type": "message",
                "role": "assistant", "model": body["model"],
                "content": [{"type": "text", "text": text}],
                "stop_reason": "end_turn", "stop_sequence": None,
                "usage": {"input_tokens": 380, "output_tokens": 24}}  # example values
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
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
