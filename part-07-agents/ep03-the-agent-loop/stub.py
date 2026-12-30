"""A local stand-in for the Messages API on 127.0.0.1:8803.

It never calls a real model. Every reply is a hand-written "example reply"
in the documented response shape: content blocks (text or tool_use),
stop_reason ("tool_use" or "end_turn"), usage. Token counts are example
values (one word of JSON = one "token"), NOT how real tokenisers count.

It also checks one rule from the tool use docs: each assistant message
with tool_use blocks must be followed by a user message whose tool_result
blocks (first in its content) answer every tool_use id.
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

GIFT = ["gift wrapping", "gift wrap", "wrapping paper",
        "wrap a present", "gift box", "presents"]


def text(t):
    return [{"type": "text", "text": t}], "end_turn"


def use(n, name, args, say=None):
    blocks = [{"type": "text", "text": say}] if say else []
    blocks.append({"type": "tool_use", "id": f"toolu_ex{n:02d}",
                   "name": name, "input": args})
    return blocks, "tool_use"


def first_text(msg):
    c = msg["content"]
    return c if isinstance(c, str) else " ".join(
        b.get("text", "") for b in c if b.get("type") == "text")


def pairing_error(msgs):
    """The docs' rule: tool_result blocks must immediately follow, ids matching."""
    for i, m in enumerate(msgs):
        if m["role"] != "assistant" or isinstance(m["content"], str):
            continue
        ids = [b["id"] for b in m["content"] if b.get("type") == "tool_use"]
        if not ids:
            continue
        nxt = msgs[i + 1]["content"] if i + 1 < len(msgs) else []
        if isinstance(nxt, str):
            nxt = []
        got = []
        for b in nxt:                      # tool_result blocks come first
            if b.get("type") != "tool_result":
                break
            got.append(b["tool_use_id"])
        missing = [x for x in ids if x not in got]
        if missing:
            return ("tool_use ids were found without tool_result "
                    "blocks immediately after: " + ", ".join(missing))
    return None


def pick(body):
    msgs = body["messages"]
    q = first_text(msgs[0])
    done = sum(1 for m in msgs if m["role"] == "assistant")
    if "BK-1004" in q:                     # two tools, one after the other
        if done == 0:
            return use(1, "get_order", {"order_id": "BK-1004"},
                       "I'll look up your order first.")
        if done == 1:
            return use(2, "check_stock", {"title": "Bread Every Day"})
        return text("BK-1004 is still processing (placed 22 Dec).\n"
                    "Bread Every Day: 3 copies in stock.")
    if "gift-wrap" in q:                   # a model that never gives up
        return use(done + 1, "search_help",
                   {"query": GIFT[done % len(GIFT)]})
    return text("I am not sure what you would like.")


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
        err = pairing_error(body["messages"])
        if err:
            return self.send(400, {"type": "error", "error": {
                "type": "invalid_request_error", "message": err}})
        content, stop = pick(body)
        self.send(200, {
            "id": "msg_stub03", "type": "message", "role": "assistant",
            "model": body["model"], "content": content,
            "stop_reason": stop, "stop_sequence": None,
            "usage": {"input_tokens": len(json.dumps(body["messages"]).split()),
                      "output_tokens": len(json.dumps(content).split())},
        })

    def log_message(self, *a):
        pass


class Server(HTTPServer):
    def handle_error(self, request, client_address):
        pass  # the runaway demo kills its client mid-request


if __name__ == "__main__":
    Server(("127.0.0.1", 8803), Handler).serve_forever()
