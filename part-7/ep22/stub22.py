"""A local stand-in for the Messages API on 127.0.0.1:8822.

It never calls a real model. Every reply is a hand-written "example reply"
in the documented response shape: content blocks (text or tool_use),
stop_reason, and a usage object with the documented field names.
Token counts are EXAMPLE VALUES: the stub counts 1 token per 4 characters
of JSON. Real tokenisers count differently; real usage comes from the API.

Caching is mimicked as the prompt caching docs describe it: a cache_control
block marks the end of a prefix (tools, then system); the first request
writes it (cache_creation_input_tokens), later ones within 5 minutes read it
(cache_read_input_tokens) and refresh the 5 minutes; input_tokens is what
comes after the breakpoint. The stub's minimum cacheable length is 1,024
example tokens (real minimums differ by model; see the docs).
"""
import hashlib, json, math, time
from http.server import BaseHTTPRequestHandler, HTTPServer

TTL, MIN_CACHE = 300, 1024
CACHE = {}                       # (model, prefix hash) -> last used time


def tok(x):
    return math.ceil(len(json.dumps(x)) / 4)


def text(t):
    return [{"type": "text", "text": t}], "end_turn"


def use(n, name, args):
    return [{"type": "tool_use", "id": f"toolu_ex{n:02d}",
             "name": name, "input": args}], "tool_use"


GIFT = ["gift wrapping", "gift wrap", "wrapping paper", "gift box",
        "wrap a present", "presents", "gift message", "ribbon"]


def pick(body):
    msgs = body["messages"]
    q = msgs[0]["content"]
    done = sum(1 for m in msgs if m["role"] == "assistant")
    if "gift-wrap" in q:                     # never gives up
        return use(done + 1, "search_help", {"query": GIFT[done % len(GIFT)]})
    if "BK-1006" in q:
        if done == 0:
            return use(1, "get_order", {"order_id": "BK-1006"})
        if done == 1:
            return use(2, "check_stock", {"title": "Atlas of Rain"})
        return text("Atlas of Rain has 2 copies in stock right now.")
    if "BK-1003" in q:
        if done == 0:
            return use(1, "get_order", {"order_id": "BK-1003"})
        return text("BK-1003 has been dispatched. It is an international order, "
                    "so allow 7 to 14 working days.")
    if "ebook" in q:
        if done == 0:
            return use(1, "search_help", {"query": "return an ebook"})
        return text("Ebooks cannot be returned once downloaded. "
                    "If the file is faulty, we will send a working copy.")
    return text("Sorry, I am not sure what you would like.")


def usage(body, content):
    tools, system = body.get("tools", []), body.get("system", [])
    total = tok(tools) + tok(system) + tok(body["messages"])
    u = {"input_tokens": total, "output_tokens": tok(content),
         "cache_creation_input_tokens": 0, "cache_read_input_tokens": 0}
    marked = isinstance(system, list) and system and "cache_control" in system[-1]
    prefix = tok(tools) + tok(system)
    if marked and prefix >= MIN_CACHE:
        key = (body["model"], hashlib.sha256(
            json.dumps([tools, system]).encode()).hexdigest())
        now = time.time()
        if key in CACHE and now - CACHE[key] < TTL:
            u["cache_read_input_tokens"] = prefix
        else:
            u["cache_creation_input_tokens"] = prefix
        CACHE[key] = now                     # written or refreshed
        u["input_tokens"] = total - prefix
    return u


class Handler(BaseHTTPRequestHandler):
    def send(self, code, out):
        data = json.dumps(out).encode()
        self.send_response(code)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        if self.path.startswith("/v1/messages/reset"):
            CACHE.clear()
            return self.send(200, {"ok": True})
        if self.path.startswith("/v1/messages/count_tokens"):
            n = tok(body.get("tools", [])) + tok(body.get("system", [])) \
                + tok(body["messages"])
            return self.send(200, {"input_tokens": n})
        content, stop = pick(body)
        self.send(200, {
            "id": "msg_stub22", "type": "message", "role": "assistant",
            "model": body["model"], "content": content,
            "stop_reason": stop, "stop_sequence": None,
            "usage": usage(body, content)})

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8822), Handler).serve_forever()
