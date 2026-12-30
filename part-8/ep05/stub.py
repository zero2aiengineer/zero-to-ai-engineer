"""A local stand-in for the Messages API on 127.0.0.1:8805 (Production #5).

It never calls a real model. Every reply is a hand-written "example reply"
in the documented response shape: content blocks (text or tool_use),
stop_reason, usage. Token counts are EXAMPLE values (one word of JSON =
one "token"), not how a real tokeniser counts.

Like the real API, input_tokens leaves out cached tokens: a system block
marked cache_control is counted as cache_creation_input_tokens the first
time the stub sees it and cache_read_input_tokens after that.
"""
import json, re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SEEN = set()   # system prompts already "cached"


def words(x):
    return len(json.dumps(x).split())


def reply(msgs):
    first = msgs[0]["content"]
    q = first if isinstance(first, str) else first[0]["text"]
    last = msgs[-1]["content"]
    if isinstance(last, list) and last[0].get("type") == "tool_result":
        out = json.loads(last[0]["content"])           # real tool data
        if "status" in out:
            t = f"{out['id']}: {out['status']}, placed {out['placed']}."
        elif out.get("in_stock"):
            t = f"{out['title']}: {out['in_stock']} in stock."
        else:
            when = out.get("restock") or out.get("release")
            t = f"{out['title']} is out of stock until {when}."
        return [{"type": "text", "text": t}], "end_turn"
    m = re.search(r"BK-\d{4}", q)
    if m:
        call = ("get_order", {"order_id": m.group()})
    else:
        title = re.search(r"Is (.+) in stock", q).group(1)
        call = ("check_stock", {"title": title})
    n = len(msgs)
    return [{"type": "tool_use", "id": f"toolu_ex{n:02d}{len(q):02d}",
             "name": call[0], "input": call[1]}], "tool_use"


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        content, stop = reply(body["messages"])
        sys_text = " ".join(b["text"] for b in body.get("system", []))
        sw = len(sys_text.split())
        cached = sys_text in SEEN
        SEEN.add(sys_text)
        out = {"id": f"msg_ex{len(SEEN)}{words(body['messages']):04d}",
               "type": "message", "role": "assistant",
               "model": body["model"], "content": content,
               "stop_reason": stop, "stop_sequence": None,
               "usage": {"input_tokens": words(body["messages"]),
                         "output_tokens": words(content),
                         "cache_creation_input_tokens": 0 if cached else sw,
                         "cache_read_input_tokens": sw if cached else 0}}
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8805), Handler).serve_forever()
