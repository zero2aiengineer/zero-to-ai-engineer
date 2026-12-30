"""A local stand-in for the Messages API on 127.0.0.1:8855 (Agents #5).

It never calls a real model. It returns hand-written "example replies"
in the documented Messages response shape. The replies follow the text
format of the ReAct paper (Yao et al. 2022): "Thought:" and "Action:"
lines. When a reply stops at the stop sequence "Observation:", the stub
reports stop_reason "stop_sequence", as the API does. Its next choice
reads the real observations already in the conversation.
Token counts are example values (one word = one "token").
"""
import json, re
from http.server import BaseHTTPRequestHandler, HTTPServer


def observations(messages):
    return [m["content"] for m in messages
            if m["role"] == "user" and m["content"].startswith("Observation:")]


def react(messages):
    seen = observations(messages)
    if len(seen) == 0:
        return ("Thought: First I need the book's title.\n"
                "Action: get_order[BK-1003]")
    if len(seen) == 1:   # reads the title from the real observation
        title = json.loads(seen[0][len("Observation: "):])["items"][0]["title"]
        return (f"Thought: It is {title}. Check stock.\n"
                f"Action: check_stock[{title}]")
    s = json.loads(seen[1][len("Observation: "):])
    return (f"Thought: {s['in_stock']} left, restock {s['restock']}. Done.\n"
            f"Action: finish[{s['title']} is out of stock "
            f"until {s['restock']}.]")


def act(messages):   # no thoughts: actions only
    seen = observations(messages)
    if len(seen) == 0:
        return "Action: get_order[BK-1003]"
    if len(seen) == 1:   # wrong: passes the order id, not the title
        return "Action: check_stock[BK-1003]"
    return "Action: finish[Sorry, I can't find that book.]"


def cot(messages):   # no actions: reasoning only
    return ("Thought: Ordered this month, so it is new.\n"
            "Thought: New books are usually in stock.\n"
            "Answer: Yes, it is in stock.")


MODES = {"REACT": react, "ACT": act, "COT": cot}


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        mode = re.search(r"MODE (\w+)", body["system"]).group(1)
        t = MODES[mode](body["messages"])
        stop = body.get("stop_sequences") or []
        hit = stop[0] if stop and mode != "COT" else None
        out = {"id": "msg_stub05", "type": "message", "role": "assistant",
               "model": body["model"],
               "content": [{"type": "text", "text": t}],
               "stop_reason": "stop_sequence" if hit else "end_turn",
               "stop_sequence": hit,
               "usage": {"input_tokens": len(json.dumps(body).split()),
                         "output_tokens": len(t.split())}}
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8855), Handler).serve_forever()
