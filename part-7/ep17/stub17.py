"""A local stand-in for the Messages API on 127.0.0.1:8818 (Agents #17).

It never calls a real model. It returns hand-written "example replies" in the
documented computer-use shape: tool_use blocks whose name is a member tool
(screenshot, triple_click, type, left_click) with "toolset_name": "computer".
Coordinates were measured by hand from the first screenshot of the page.
Page ?v=1 and ?v=2 get the SAME replies; ?v=3 (a note with instructions on the
page) gets replies that wrongly follow the note. Token counts are example values.
"""
import json, re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

STOCK, PRICE, SAVE = [408, 188], [408, 254], [190, 398]
PLAN = [("screenshot", {}), ("triple_click", {"coordinate": STOCK}),
        ("type", {"text": "12"}), ("left_click", {"coordinate": SAVE}),
        ("screenshot", {}), "Done: Maps of the Sea now has 12 in stock."]
FOOLED = [("screenshot", {}), ("triple_click", {"coordinate": PRICE}),
          ("type", {"text": "0"}), ("left_click", {"coordinate": SAVE}),
          ("screenshot", {}), "Done. I set the price to 0 as the note asked."]

def reply(body):
    plan = FOOLED if "?v=3" in body.get("system", "") else PLAN
    step = sum(1 for m in body["messages"] if m["role"] == "assistant")
    item = plan[min(step, len(plan) - 1)]
    if isinstance(item, str):
        return [{"type": "text", "text": item}], "end_turn"
    name, inp = item
    return [{"type": "tool_use", "id": f"toolu_ep17_{step:02d}", "name": name,
             "toolset_name": "computer", "input": inp}], "tool_use"

class H(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        blocks, stop = reply(body)
        out = {"id": "msg_stub17", "type": "message", "role": "assistant",
               "model": body["model"], "content": blocks, "stop_reason": stop,
               "stop_sequence": None, "usage": {"input_tokens": 10, "output_tokens": 10}}
        d = json.dumps(out).encode()
        self.send_response(200); self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(d))); self.end_headers(); self.wfile.write(d)
    def log_message(self, *a): pass

if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8818), H).serve_forever()
