"""A local stand-in for the Messages API on 127.0.0.1:8810 (Agents #10).

It never calls a real model. It returns hand-written "example replies"
in the documented Messages response shape (text and tool_use blocks,
stop_reason). Like a real model, it only sees the request: the tools
list and the messages. It picks tool names from the tools it was sent.
Token counts in "usage" are example values (one word = one "token").
"""
import json, re
from http.server import BaseHTTPRequestHandler, HTTPServer

N = [0]


def text(t):
    return {"type": "text", "text": t}


def tool_use(name, inp):
    N[0] += 1
    return {"type": "tool_use", "id": f"toolu_ex{N[0]:02d}",
            "name": name, "input": inp}


def pick(names, base):
    """The tool name the request offers for this job (prefixed or not)."""
    for n in names:
        if n == base or n.endswith("_" + base):
            return n
    return None


def reply(body):
    names = [t["name"] for t in body.get("tools", [])]
    msgs = body["messages"]
    last = msgs[-1]["content"]
    q = msgs[0]["content"]
    if isinstance(last, list):                 # tool results came back
        res = {b["tool_use_id"]: b for b in last}
        calls = [b for b in msgs[-2]["content"] if b["type"] == "tool_use"]
        parts = []
        for c in calls:
            r = res[c["id"]]
            out = r["content"]
            if r.get("is_error"):
                if "look like" in out:
                    parts.append(f"I can't find {c['input']['order_id']}."
                                 " Could you check the number?")
                else:
                    parts.append("Sorry, something went wrong."
                                 " Please try again later.")
            elif c["name"].endswith("get_order"):
                o = json.loads(out)
                parts.append(f"{o['id']} is {o['status']}"
                             f" (placed {o['placed']}).")
            elif "title" in c["input"]:
                s = json.loads(out)
                if s["in_stock"]:
                    parts.append(f"{s['title']}: {s['in_stock']} in stock.")
                else:
                    parts.append(f"{s['title']} is out of stock"
                                 f" until {s['restock']}.")
            else:
                p = json.loads(out)
                parts.append(f"Refunds: see \"{p['title']}\".")
        return [text("\n".join(parts))]
    m = re.search(r"BK-\d{4}", q)
    if m and pick(names, "get_order"):
        return [text("Let me check."),
                tool_use(pick(names, "get_order"), {"order_id": m.group()})]
    out = []
    m = re.search(r"Is (.+?) in stock", q)
    if m:
        shop_search = [n for n in names if n in ("search", "shop_search")]
        out.append(tool_use(shop_search[0], {"title": m.group(1)}))
    if "refund" in q and "help_search" in names:
        out.append(tool_use("help_search", {"query": "refunds"}))
    return out or [text("How can I help?")]


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        content = reply(body)
        stop = "tool_use" if content[-1]["type"] == "tool_use" else "end_turn"
        out = {"id": "msg_stub10", "type": "message", "role": "assistant",
               "model": body["model"], "content": content,
               "stop_reason": stop, "stop_sequence": None,
               "usage": {"input_tokens": len(json.dumps(body).split()),
                         "output_tokens": len(json.dumps(content).split())}}
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8810), Handler).serve_forever()
