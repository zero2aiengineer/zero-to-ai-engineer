"""A local stand-in for the Messages API on 127.0.0.1:8819.

It never calls a real model. It returns hand-written "example replies"
in the documented response shape, picked by the FIRST page tag in the
prompt that has a reply for the question, and (for the contact page)
by the page text it was given. Token counts are example values.
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

# (text that must be in the prompt, word in the question, example reply)
REPLIES = [
    ("Monday to Saturday", "Sunday", "No. Chat is open Monday to Saturday."),
    ("seven days a week", "Sunday", "Yes. Chat is open 8 am to 8 pm, every day."),
    ("[returns-books-2025]", "postage", "You pay the return postage."),
    ("[returns-books]", "postage", "Postage is free: print a free label."),
    ("[gift-wrap]", "wrap", "Yes, at checkout, for GBP 2.50 per book."),
]
DEFAULT = "I can't find that in these pages."


def pick(text):
    question = text.split("Question:")[-1]
    pages = text.split("Question:")[0]
    found = [(pages.find(key), reply) for key, word, reply in REPLIES
             if key in pages and word in question]
    return min(found)[1] if found else DEFAULT


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        text = body["messages"][-1]["content"]
        reply = pick(text)
        out = {
            "id": "msg_stub19", "type": "message", "role": "assistant",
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
    HTTPServer(("127.0.0.1", 8819), Handler).serve_forever()
