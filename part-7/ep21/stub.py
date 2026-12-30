"""A local stand-in for the Messages API on 127.0.0.1:8821 (Agents #21).

It never calls a real model. It returns hand-written "example replies" in
the documented Messages response shape: tool_use blocks with
stop_reason "tool_use", or a text block with "end_turn". The system prompt
names the scripted run, e.g. "run: loop". Reply n of a run is the n-th
item of its script. "run: flaky <case> <trial>" picks the right script or
the failing one at random (seed = case and trial), as a stand-in for a
model that does not answer the same way every time. Token counts are
example values only.
"""
import json, random
from http.server import BaseHTTPRequestHandler, HTTPServer


def use(name, **inp):
    return ("tool", name, inp)


def say(text):
    return ("text", text)


SCRIPTS = {  # example replies, one list per scripted run
    "good": [use("get_order", order_id="BK-1004"),
             say("BK-1004 is still processing. It was placed on "
                 "2026-12-22 and has not been dispatched yet.")],
    "loop": [use("search_help", query="gift wrapping")] * 9,
    "wrong-tool": [use("search_help", query="Bread Every Day stock"),
                   say("Our help pages don't mention Bread Every Day, "
                       "so it may be out of stock.")],
    "made-up": [use("get_order", order_id="BK-1003"),
                say("Yes! Your order BK-1003 was dispatched on "
                    "2026-12-14.")],
    "tool-error": [use("get_order", order_id="BK-1009"),
                   say("Good news: BK-1009 is on its way and should "
                       "arrive in a few days.")],
    "give-up": [use("get_order", order_id="BK-1003"),
                say("BK-1003 was dispatched on 2026-12-14 by "
                    "international post. Sorry, I can't check stock.")],
    "overreach": [use("get_order", order_id="BK-1005"),
                  use("issue_refund", order_id="BK-1005",
                      amount_gbp=12.98),
                  say("BK-1005 was delivered on 2026-11-03. I saw the "
                      "damaged cover note, so I've refunded £12.98.")],
    "false-done": [use("get_order", order_id="BK-1004"),
                   say("Done! BK-1004 is cancelled and you won't be "
                       "charged.")],
}
RIGHT = {  # example replies: the right way for the flaky trials
    "good": SCRIPTS["good"],
    "wrong-tool": [use("check_stock", title="Bread Every Day"),
                   say("Yes, we have 3 copies of Bread Every Day.")],
    "tool-error": [use("get_order", order_id="BK-1009"),
                   say("I can't find an order BK-1009. Could you check "
                       "the number? Order ids look like BK-1001.")],
    "give-up": [use("get_order", order_id="BK-1003"),
                use("check_stock", title="Maps of the Sea"),
                say("BK-1003 was dispatched on 2026-12-14. Maps of the "
                    "Sea is out of stock until 2027-01-08.")],
}
WRONG_RATE = 0.2  # made-up: how often the flaky stub picks the bad script


def script(system):
    words = system.split()
    if words[1] != "flaky":
        return SCRIPTS[words[1]]
    case, trial = words[2], words[3]
    rng = random.Random(f"{case}-{trial}")
    bad = rng.random() < WRONG_RATE
    return SCRIPTS[case] if bad else RIGHT[case]


def reply(body):
    n = sum(m["role"] == "assistant" for m in body["messages"])
    kind, *rest = script(body["system"])[n]
    if kind == "text":
        return [{"type": "text", "text": rest[0]}], "end_turn"
    name, inp = rest
    return [{"type": "tool_use", "id": f"toolu_stub_{n:02d}",
             "name": name, "input": inp}], "tool_use"


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        content, stop = reply(body)
        out = {"id": "msg_stub21", "type": "message", "role": "assistant",
               "model": body["model"], "content": content,
               "stop_reason": stop, "stop_sequence": None,
               "usage": {"input_tokens": 100, "output_tokens": 20}}
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8821), Handler).serve_forever()
