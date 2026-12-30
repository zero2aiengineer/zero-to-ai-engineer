"""A local stand-in for the Messages API on 127.0.0.1:8812 (RAG #12).

It never calls a real model. It returns hand-written "example replies" in
the documented Messages response shape. Token counts are example values.
If the request holds document blocks with citations enabled, it returns an
example reply whose citation follows the documented char_location shape,
with indices computed from the document text it was sent.
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

# (word in the question, grounded prompt?, example reply)
REPLIES = [
    ("audiobooks", False, "Yes. Audiobooks download on release day."),
    ("audiobooks", True, "I don't know. These pages don't say."),
    ("paperback", False, "You have 30 days to return it."),
    ("paperback", True, "Within 30 days of delivery [returns-books]."),
    ("shipping", True, "Free over GBP 25 [delivery-cost].\n"
                       "Express is free too [delivery-express]."),
]
DEFAULT = "I don't know. These pages don't say."
CITE = ("returns-books", "You can return physical books within 30 days of "
        "delivery for a full refund, as long as they are unused.")


def text_reply(prompt):
    question = prompt.split("Question:")[-1]
    grounded = "cite its page id" in prompt
    for word, g, reply in REPLIES:
        if word in question and g == grounded:
            return [{"type": "text", "text": reply}]
    return [{"type": "text", "text": DEFAULT}]


def cited_reply(content):
    docs = [b for b in content if b["type"] == "document"]
    for n, d in enumerate(docs):
        if d.get("title") == CITE[0]:
            data = d["source"]["data"]
            start = data.find(CITE[1])
            return [{"type": "text", "text": "You have 30 days from delivery.",
                     "citations": [{"type": "char_location",
                                    "cited_text": CITE[1],
                                    "document_index": n,
                                    "document_title": d["title"],
                                    "start_char_index": start,
                                    "end_char_index": start + len(CITE[1])}]}]
    return [{"type": "text", "text": DEFAULT}]


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        content = body["messages"][-1]["content"]
        if isinstance(content, str):
            blocks, n_in = text_reply(content), len(content.split())
        else:
            blocks, n_in = cited_reply(content), 400
        out = {
            "id": "msg_stub12", "type": "message", "role": "assistant",
            "model": body["model"], "content": blocks,
            "stop_reason": "end_turn", "stop_sequence": None,
            "usage": {"input_tokens": n_in,
                      "output_tokens": sum(len(b["text"].split()) for b in blocks)},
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
    HTTPServer(("127.0.0.1", 8812), Handler).serve_forever()
