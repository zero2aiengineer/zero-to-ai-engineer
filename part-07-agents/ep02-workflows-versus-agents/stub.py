"""A local stand-in for the Messages API on 127.0.0.1:8822 (Agents #2).

It never calls a real model. It returns hand-written "example replies" in
the documented Messages response shape: text blocks, or tool_use blocks
with stop_reason "tool_use". Its next choice depends on the tool results
already in the conversation, the way a model reads them. Token counts are
example values (one word = one "token"), not how real tokenisers count.
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

# Workflow mode (no tools): (words in the customer message, example reply)
WRITE = [
    ("another copy", "BK-1003 (Maps of the Sea) is on its way by "
                     "international delivery. I can't see stock, sorry."),
    ("Where is", "BK-1003 (Maps of the Sea) has been dispatched by "
                 "international delivery."),
]


def first_text(messages):
    c = messages[0]["content"]
    return c if isinstance(c, str) else c[0]["text"]


def tool_results(messages):
    out = []
    for m in messages:
        if m["role"] == "user" and isinstance(m["content"], list):
            out += [json.loads(b["content"]) for b in m["content"]
                    if b.get("type") == "tool_result"]
    return out


def use(n, name, **args):
    return [{"type": "tool_use", "id": f"toolu_ep02_{n:02d}",
             "name": name, "input": args}]


def text(t):
    return [{"type": "text", "text": t}]


def agent_reply(messages):
    """Choose the next step from the question and the results so far."""
    q, seen = first_text(messages), tool_results(messages)
    n = len(seen) + 1
    if "another copy" in q:
        if n == 1:
            return use(n, "get_order", order_id="BK-1003")
        if n == 2:   # reads the title from the order it was given
            return use(n, "check_stock", title=seen[0]["items"][0]["title"])
        if n == 3:
            return use(n, "search_help",
                       query="international delivery working days")
        s = seen[1]
        return text(f"BK-1003 is on its way: international delivery takes "
                    f"7-14 working days. A new copy of {s['title']} is out "
                    f"of stock until {s['restock']}.")
    if "Where is" in q:
        if n == 1:
            return use(n, "get_order", order_id="BK-1003")
        o = seen[0]
        return text(f"{o['id']} ({o['items'][0]['title']}) has been "
                    f"dispatched by international delivery.")
    if "in stock" in q:
        if n == 1:
            return use(n, "check_stock", title="Bread Every Day")
        s = seen[0]
        return text(f"Yes, {s['in_stock']} copies of {s['title']} "
                    f"are in stock.")
    return text("Sorry, I can't help with that.")


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        msgs = body["messages"]
        if "tools" in body:
            blocks = agent_reply(msgs)
        else:
            p = msgs[-1]["content"]
            blocks = text(next((r for w, r in WRITE if w in p),
                               "Sorry, I can't help with that."))
        stop = "tool_use" if blocks[0]["type"] == "tool_use" else "end_turn"
        n_in = len(json.dumps(msgs).split())
        n_out = len(json.dumps(blocks).split())
        out = {"id": "msg_stub02", "type": "message", "role": "assistant",
               "model": body["model"], "content": blocks,
               "stop_reason": stop, "stop_sequence": None,
               "usage": {"input_tokens": n_in, "output_tokens": n_out}}
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8822), Handler).serve_forever()
