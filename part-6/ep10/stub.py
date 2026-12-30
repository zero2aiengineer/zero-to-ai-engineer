"""A local stand-in for the Messages API on 127.0.0.1.

It never calls a real model. It returns hand-written "example rewrites"
and "example passages" in the documented response shape. Token counts
are example values (one word = one "token" here, NOT how real
tokenisers count)."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

# (text that must appear in the prompt, example reply). First match wins.
REPLIES = [
    # HyDE passages (the 5-10 days is a false detail on purpose)
    ("to Spain take?\nPassage:",
     "Delivery to Spain usually takes 5 to 10 working "
     "days. International orders may have to pay "
     "customs fees when they arrive."),
    # standalone rewrites of the customer's last message
    ("customer: And ebooks?", "Can I return an ebook?"),
    ("customer: what if it's for my sister in Madrid?",
     "How long does international delivery to Spain take?"),
    ("customer: my order came and honestly the book",
     "What should I do if my book arrived damaged?"),
    ("customer: how many gadgets can i have them on",
     "How many devices can I read ebooks on?"),
    ("customer: ok and how long till i get my money?",
     "How long does a refund take after a return?"),
    ("customer: hiya! my nan got me a voucher",
     "Can I use a gift card to pay for delivery?"),
    ("customer: does that work on ebooks too?",
     "Does the student discount apply to ebooks?"),
    ("customer: if i get it in before lunch",
     "Does express delivery arrive the next day if I "
     "order before noon?"),
]


def pick(text):
    for needle, reply in REPLIES:
        if needle in text:
            return reply
    return "I am not sure."


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        text = body["messages"][-1]["content"]
        reply = pick(text)
        out = {
            "id": "msg_stub10", "type": "message", "role": "assistant",
            "model": body["model"],
            "content": [{"type": "text", "text": reply}],
            "stop_reason": "end_turn", "stop_sequence": None,
            "usage": {"input_tokens": len(text.split()),
                      "output_tokens": len(reply.split())},
        }
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8799), Handler).serve_forever()
