"""A local stand-in for the Messages API on 127.0.0.1:8812 (Agents #12).

It never calls a real model. It returns hand-written "example replies" in
the documented Messages response shape. For the router (tool_choice forces
the route tool) it returns the hand-written category below, including one
wrong label and one value outside the enum. For a handler it picks a tool
from the tools it was given, then writes a reply from the real tool
results. Token counts are example values, not real tokeniser counts.
"""
import json, re
from http.server import BaseHTTPRequestHandler, HTTPServer

# example replies: the category the "model" picks for each message
LABEL = {
    "Where is my order BK-1003?": "order_status",
    "My parcel still hasn't come.": "order_status",
    "When will BK-1007 arrive?": "stock",          # wrong: a misroute
    "Can I send back BK-1001?": "returns",
    "The cover was damaged. Refund please.": "returns",
    "How do I return an ebook?": "returns",
    "Is Maps of the Sea in stock?": "stock",
    "Do you have Night Trains?": "stock",
    "I can't log in.": "account",
    "Please delete my account.": "account",
    "Do you sell gift cards?": "gift_cards",       # not in the enum
    "Is there a student discount?": "other",
}
TITLES = ["Maps of the Sea", "Night Trains", "Bread Every Day",
          "The Quiet Garden", "Atlas of Rain", "Small Engines"]


def results(messages):
    out = []
    for m in messages:
        if m["role"] == "user" and isinstance(m["content"], list):
            out += [json.loads(b["content"]) for b in m["content"]
                    if b.get("type") == "tool_result"]
    return out


def use(n, name, **args):
    return [{"type": "tool_use", "id": f"toolu_ep12_{n:02d}",
             "name": name, "input": args}]


def text(t):
    return [{"type": "text", "text": t}]


def query(q):
    """The search words the "model" picks (example reply)."""
    if "log in" in q or "password" in q:
        return "reset password sign in"
    if "ebook" in q:
        return "ebooks cannot be returned once downloaded"
    return "return books refund"


def handler_reply(body):
    q = body["messages"][0]["content"]
    names = [t["name"] for t in body.get("tools", [])]
    seen = results(body["messages"])
    oid = re.search(r"BK-\d{4}", q)
    if not names:
        return text("Thanks for asking. A person from the shop will reply.")
    if names == ["check_stock"]:
        if not seen:
            title = next((t for t in TITLES if t in q),
                         oid.group() if oid else q)
            return use(1, "check_stock", title=title)
        s = seen[0]
        if "error" in s:
            return text(f"Sorry, I can't find a book called {s['error'].split(chr(39))[1]}.")
        if s["in_stock"]:
            return text(f"Yes: {s['in_stock']} copies of {s['title']} in stock.")
        return text(f"{s['title']} is out of stock until "
                    f"{s.get('restock') or s.get('release')}.")
    if "get_order" in names and oid and not seen:
        return use(1, "get_order", order_id=oid.group())
    if names == ["get_order"]:
        if not seen:
            return text("Please send your order id, e.g. BK-1001.")
        o = seen[0]
        title = o["items"][0]["title"].split(" (")[0]
        if o.get("release"):
            return text(f"{o['id']} ({title}) is a pre-order. "
                        f"It comes out on {o['release']}.")
        return text(f"{o['id']} ({title}) is {o['status']}.")
    if "search_help" in names and len(seen) < (2 if oid else 1):
        return use(len(seen) + 1, "search_help", query=query(q))
    page = seen[-1][0]
    return text(f"From our help page '{page['title']}': "
                f"{page['text'].split('. ')[0]}.")


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        tc = body.get("tool_choice") or {}
        if tc.get("type") == "tool" and tc.get("name") == "route":
            q = body["messages"][0]["content"]
            blocks = use(0, "route", category=LABEL.get(q, "other"))
        else:
            blocks = handler_reply(body)
        stop = "tool_use" if blocks[0]["type"] == "tool_use" else "end_turn"
        out = {"id": "msg_stub12", "type": "message", "role": "assistant",
               "model": body["model"], "content": blocks,
               "stop_reason": stop, "stop_sequence": None,
               "usage": {"input_tokens": 10, "output_tokens": 10}}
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
