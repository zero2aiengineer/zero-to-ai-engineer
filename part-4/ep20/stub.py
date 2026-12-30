"""A local stand-in for the Messages API on 127.0.0.1:18943.

It never calls a real model. POST /v1/messages returns a hand-written
"example reply": JSON for the invoice it was sent, in the documented
response shape. It picks the reply by the invoice number in the text,
or, for a document (PDF) block, the one PDF invoice. Two replies are
WRONG on purpose, to show what the checks catch:
  hill-dairy: date read as 2026-05-11 (the invoice says 05/11/2026, 5 Nov)
  bean-barn:  tea amount read as 21.60 (the invoice says 12.60)
Token counts are example values (one word = one "token").
It prints to stderr whether each request carried output_config.format.
"""
import json, sys
from http.server import BaseHTTPRequestHandler, HTTPServer

PORT = 18943


def line(item, qty, unit, amount):
    return {"item": item, "qty": qty, "unit": unit, "amount": amount}


REPLIES = {
 "INV-1041": {"supplier": "Green Farm Eggs", "number": "INV-1041",
   "date": "2026-11-03", "currency": "USD",
   "lines": [line("Eggs, tray of 30", 4, 9.6, 38.4), line("Delivery", 1, 5.0, 5.0)],
   "total": 43.4},
 "HD-208": {"supplier": "Hill Dairy Ltd", "number": "HD-208",
   "date": "2026-05-11", "currency": "USD",          # wrong on purpose
   "lines": [line("Milk 1 L", 24, 1.1, 26.4), line("Butter 250 g", 6, 2.35, 14.1)],
   "total": 40.5},
 "BB-5512": {"supplier": "Bean Barn", "number": "BB-5512",
   "date": "2026-11-10", "currency": "USD",
   "lines": [line("Coffee beans 1 kg", 2, 18.5, 37.0),
             line("Tea, 100 bags", 3, 4.2, 21.6)],  # wrong on purpose
   "total": 49.6},
 "PDF": {"supplier": "Rice & Co", "number": "RC-77",
   "date": "2026-11-07", "currency": "USD",
   "lines": [line("Rice 5 kg", 3, 11.25, 33.75), line("Flour 2 kg", 4, 3.8, 15.2)],
   "total": 48.95},
}


def pick(blocks):
    for b in blocks:
        if b["type"] == "document":
            return REPLIES["PDF"]
    text = " ".join(b.get("text", "") for b in blocks)
    for key, reply in REPLIES.items():
        if key in text:
            return reply
    return None


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        blocks = body["messages"][-1]["content"]
        if isinstance(blocks, str):
            blocks = [{"type": "text", "text": blocks}]
        fmt = (body.get("output_config") or {}).get("format")
        print("STUB output_config.format sent:", bool(fmt),
              "| block types:", [b["type"] for b in blocks],
              file=sys.stderr, flush=True)
        reply = pick(blocks)
        text = json.dumps(reply) if (fmt and reply) else "I could not find an invoice."
        out = {"id": "msg_stub20", "type": "message", "role": "assistant",
               "model": body["model"],
               "content": [{"type": "text", "text": text}],
               "stop_reason": "end_turn", "stop_sequence": None,
               "usage": {"input_tokens": 100, "output_tokens": len(text.split())}}
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
