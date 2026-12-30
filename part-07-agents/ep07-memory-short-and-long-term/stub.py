"""A local stand-in for the Messages API on 127.0.0.1:8807 (Agents #7).

It never calls a real model. It returns hand-written "example replies"
in the documented Messages response shape (text and tool_use blocks,
stop_reason). Like a real model, it can only use what is in the request:
it reads the system prompt and the messages it was sent, nothing else.
Token counts in "usage" are example values (one word = one "token").
"""
import json, re
from http.server import BaseHTTPRequestHandler, HTTPServer

N = [0]


def text_of(m):
    c = m["content"]
    if isinstance(c, str):
        return c
    return " ".join(b.get("text", "") + json.dumps(b.get("input", ""))
                    + str(b.get("content", "")) for b in c)


def tool_use(name, inp):
    N[0] += 1
    return {"type": "tool_use", "id": f"toolu_stub{N[0]:02d}",
            "name": name, "input": inp}


def text(t):
    return {"type": "text", "text": t}


def summary(body):   # MODE SUMMARY: summarise the transcript it was sent
    seen = " ".join(text_of(m) for m in body["messages"])
    parts = []
    if "Jo Kim" in seen:
        parts.append("Summary: Jo Kim (C003).")
    if "never by phone" in seen:
        parts.append("Wants email, never phone.")
    if "BK-1005" in seen:
        parts.append("BK-1005 (Small Engines): damaged cover.")
    return [text("\n".join(parts))]


def chat(body):
    msgs = body["messages"]
    everything = body.get("system", "") + " " + " ".join(text_of(m) for m in msgs)
    last = msgs[-1]["content"]
    if not isinstance(last, str):   # a tool_result came back
        prev = [b for b in msgs[-2]["content"] if b["type"] == "tool_use"][0]
        out = json.loads(last[0]["content"])
        if prev["name"] == "get_order":
            return [tool_use("remember", {"key": "open_issue",
                    "value": f"{out['id']} damaged cover"})]
        if prev["name"] == "check_stock":
            if out["in_stock"]:
                return [text(f"Yes: {out['in_stock']} copies of {out['title']}.")]
            return [text(f"{out['title']} is back on {out['restock']}.")]
        if prev["name"] == "remember" and prev["input"]["key"] == "contact":
            return [text("Noted: email only, no phone calls.")]
        if prev["name"] == "remember":
            return [text("Sorry about that. I can see the note on BK-1005.")]
    q = last
    if "I'm Jo" in q:
        return [text("Hello Jo! How can I help?")]
    if "never by phone" in q:
        return [tool_use("remember", {"key": "contact",
                "value": "email only, never phone"})]
    m = re.search(r"BK-\d{4}", q)
    if m:
        return [tool_use("get_order", {"order_id": m.group()})]
    m = re.search(r"Is (.+) in stock", q)
    if m:
        return [tool_use("check_stock", {"title": m.group(1)})]
    if "come back" in q:
        return [tool_use("check_stock", {"title": "Maps of the Sea"})]
    if "damaged cover" in q:
        order = re.search(r"BK-\d{4}", everything)
        if not order:
            return [text("Which order is that?")]
        how = ("I'll email you." if "email" in everything
               else "Can I phone you?")
        return [text(f"{order.group()}: new copy or refund. {how}")]
    return [text("How can I help?")]


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        mode = "SUMMARY" if "MODE SUMMARY" in body.get("system", "") else "CHAT"
        content = summary(body) if mode == "SUMMARY" else chat(body)
        stop = "tool_use" if content[-1]["type"] == "tool_use" else "end_turn"
        out = {"id": "msg_stub07", "type": "message", "role": "assistant",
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
    HTTPServer(("127.0.0.1", 8807), Handler).serve_forever()
