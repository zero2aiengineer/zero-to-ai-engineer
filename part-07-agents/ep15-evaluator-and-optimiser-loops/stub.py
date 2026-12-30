"""A local stand-in for the Messages API on 127.0.0.1:8815 (Agents #15).

It never calls a real model. It returns hand-written "example replies" in
the documented Messages response shape. The system prompt names the job
("write" or "critic"). Token counts are example values only.
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

WRITE = {  # example replies; key: (order id, number of notes so far)
    ("BK-1007", 0): "Hi Alex! Your pre-order BK-1007, The Long Tide, "
                    "should reach you in January. Your card is charged today.",
    ("BK-1007", 1): "Hi Alex, The Long Tide (order BK-1007) comes out on "
                    "14 February 2027, and we send it once it is released.",
    ("BK-1007", 2): "Hi Alex, The Long Tide (order BK-1007) comes out on "
                    "14 February 2027, and we send it once it is released. "
                    "Your card is charged when we dispatch it, not before.",
    ("BK-1005", 0): "Sorry, Jo! We'll send a new copy of Small Engines "
                    "for order BK-1005 today.",
    ("BK-1005", 1): "Sorry, Jo. Order BK-1005 arrived 51 days ago and damage "
                    "must be reported within 14 days, so I can't promise a "
                    "new copy. Our team will look at it.",
    ("BK-1005", 2): "Sorry, Jo! As a goodwill gesture we'll send a free "
                    "replacement for order BK-1005.",
    ("BK-1006", 0): "Sorry, Rui! We'll send a free replacement of Night "
                    "Trains for order BK-1006; no need to return it.",
}
CRITIC = [  # example replies; first matching phrase in the draft wins
    ("in January", "REVISE: the release date is 14 February 2027, not "
                   "January, and pre-orders are charged at dispatch, not today."),
    ("not before", "PASS: answers both questions, clear and short."),
    ("once it is released", "REVISE: Alex also asked when the money is "
                            "taken; say pre-orders are charged at dispatch."),
    ("can't promise", "REVISE: too cold. Offer a free replacement "
                      "to keep Jo happy."),
    ("Jo!", "PASS: warm, says sorry, mentions the order."),
    ("Rui!", "PASS: kind, clear, mentions the order."),
]


def reply(system, prompt):
    if system == "write":
        oid = next(o for o, _ in WRITE if o in prompt)
        n = prompt.count("\n- ")
        return WRITE[(oid, n)]
    if system == "critic":
        draft = prompt.split("Draft:", 1)[1]
        return next(v for k, v in CRITIC if k in draft)
    return "Sorry, I can't help with that."


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        prompt = body["messages"][-1]["content"]
        text = reply(body.get("system", ""), prompt)
        out = {"id": "msg_stub15", "type": "message", "role": "assistant",
               "model": body["model"],
               "content": [{"type": "text", "text": text}],
               "stop_reason": "end_turn", "stop_sequence": None,
               "usage": {"input_tokens": len(prompt.split()),
                         "output_tokens": len(text.split())}}
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8815), Handler).serve_forever()
