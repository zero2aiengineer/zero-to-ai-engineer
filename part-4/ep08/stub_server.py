"""A local stand-in for the Messages API on 127.0.0.1:18437.

It never calls a real model. It returns hand-written "example replies"
in the documented response shape (id, type, role, model, content,
stop_reason, stop_sequence, usage). With tools, it answers a question
with a tool_use block; after a tool_result it answers in text.
Token counts are made-up example values.
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

ITEMS = ["eggs", "milk", "rice", "flour"]


def find_item(text):
    for item in ITEMS:
        if item in text:
            return item
    return "eggs"


def reply(body):
    msgs = body["messages"]
    last = msgs[-1]["content"]
    if "tools" not in body:  # no tools: it can only read the prompt
        return [{"type": "text", "text": "You have 12 eggs."}], "end_turn"
    if isinstance(last, str):  # a question: ask for the tool
        item = find_item(last)
        tid = "toolu_stub01" if item != "flour" else "toolu_stub02"
        return [{"type": "tool_use", "id": tid, "name": "get_stock",
                 "input": {"item": item}}], "tool_use"
    res = [b for b in last if b.get("type") == "tool_result"][0]
    asked = [b for b in msgs[-2]["content"] if b["type"] == "tool_use"][0]
    item = asked["input"]["item"]
    if res.get("is_error"):
        text = f"You have no {item} in the pantry."
    else:
        text = f"You have {res['content']} {item}."
    return [{"type": "text", "text": text}], "end_turn"


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        content, stop = reply(body)
        out = {
            "id": "msg_stub01",
            "type": "message",
            "role": "assistant",
            "model": body["model"],
            "content": content,
            "stop_reason": stop,
            "stop_sequence": None,
            "usage": {"input_tokens": 400, "output_tokens": 20},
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
    HTTPServer(("127.0.0.1", 18437), Handler).serve_forever()
