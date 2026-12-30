"""A local stand-in for the Messages API on 127.0.0.1 (port from argv).

It never calls a real model. Every reply is a hand-written "example reply"
in the documented response shape: content blocks (text or tool_use),
stop_reason ("tool_use" or "end_turn"), usage. Token counts are example
values (one word of JSON = one "token"), NOT how real tokenisers count.

Port 8806, normal mode:
- shop tools, no plan: it handles the damaged cover, then stops
  (it forgets the other two parts: a missing-step error);
- make_plan: a four-step plan that orders the book without checking
  stock; after a FAILED step it plans to ask the customer instead;
- no tools: the reply, written from the results it is sent.
Port 8807, "stubborn" mode: every replan tries place_order again.
"""
import json, sys
from http.server import BaseHTTPRequestHandler, HTTPServer

STUBBORN = sys.argv[2:] == ["stubborn"]


def use(n, name, args, stop="tool_use"):
    return [{"type": "tool_use", "id": f"toolu_ex{n:02d}",
             "name": name, "input": args}], stop


def text(t):
    return [{"type": "text", "text": t}], "end_turn"


FIRST_PLAN = {"steps": [
    {"tool": "get_order", "args": {"order_id": "BK-1005"}},
    {"tool": "send_replacement", "args": {"order_id": "BK-1005"}},
    {"tool": "get_order", "args": {"order_id": "BK-1004"}},
    {"tool": "place_order",
     "args": {"customer": "C003", "title": "Maps of the Sea"}}]}
NEW_PLAN = {"steps": [
    {"tool": "ask_customer", "args": {"question":
     "Maps of the Sea is back on 2027-01-08. Order it then?"}}]}
AGAIN = {"steps": [
    {"tool": "place_order",
     "args": {"customer": "C003", "title": "Maps of the Sea"}}]}


def pick(body):
    names = [t["name"] for t in body.get("tools", [])]
    msgs = body["messages"]
    first = msgs[0]["content"]
    if names == ["make_plan"]:
        if "FAILED" not in first:
            return use(1, "make_plan", FIRST_PLAN)
        return use(2, "make_plan", AGAIN if STUBBORN else NEW_PLAN)
    if names:                                   # no plan: one tool at a time
        done = sum(1 for m in msgs if m["role"] == "user"
                   and isinstance(m["content"], list))
        if done == 0:
            return use(1, "get_order", {"order_id": "BK-1005"})
        if done == 1:
            return use(2, "send_replacement", {"order_id": "BK-1005"})
        return text("Sorry! Replacement RP-1005 is on its way.")
    res = json.loads(first.split("Results: ", 1)[1].split("\n")[0])
    by = {r["step"]["tool"] + str(r["step"]["args"].get("order_id", "")):
          r["result"] for r in res}
    rp = by["send_replacementBK-1005"]["replacement"]
    st = by["get_orderBK-1004"]["status"]
    q = [r["result"]["asked"] for r in res
         if r["step"]["tool"] == "ask_customer"][-1]
    return text(f"Sorry about the cover: replacement {rp} is on its "
                f"way. BK-1004 is {st}. {q}")


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        content, stop = pick(body)
        data = json.dumps({
            "id": "msg_stub06", "type": "message", "role": "assistant",
            "model": body["model"], "content": content,
            "stop_reason": stop, "stop_sequence": None,
            "usage": {"input_tokens": len(json.dumps(body["messages"]).split()),
                      "output_tokens": len(json.dumps(content).split())},
        }).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", int(sys.argv[1])), Handler).serve_forever()
