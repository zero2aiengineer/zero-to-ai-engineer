"""A local stand-in for the Messages API on 127.0.0.1:8811 (Agents #11).

It never calls a real model. It returns hand-written "example replies" in
the documented Messages response shape. The system prompt names the step
("extract", "draft", "all"). Token counts are example values only.
"""
import json, sys
from http.server import BaseHTTPRequestHandler, HTTPServer

EXTRACT = {  # example replies for step 1
    "BK-1005": '{"order_id": "BK-1005", "issue": "damaged cover"}',
    "BK-1006": '{"order_id": "BK-1006", "issue": "crushed corner"}',
    "BK-101 ": '{"order_id": "BK-1010", "issue": "torn page"}',  # wrong: pads the id
}
D1 = ("Sorry your copy of Small Engines arrived damaged! "
      "We'll send a free replacement for order BK-1005 today.")
D2 = ("Sorry Small Engines arrived damaged. Damage must be reported "
      "within 14 days; order BK-1005 arrived on 2026-11-03, so I can't "
      "promise a replacement. Our team will review it.")
RUI = ("Sorry Night Trains arrived damaged. We'll send a free "
       "replacement for order BK-1006; no need to return it.")
ALL = ("So sorry about the damaged cover! We'll send a free replacement "
       "of Small Engines (order BK-1005) right away.")


def reply(system, prompt):
    if system == "extract":
        return next(v for k, v in EXTRACT.items() if k in prompt + " ")
    if system == "draft":
        if "BK-1006" in prompt:
            return RUI
        return D2 if "failed a check" in prompt else D1
    if system == "all":
        return ALL
    return "Sorry, I can't help with that."


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        prompt = body["messages"][-1]["content"]
        text = reply(body.get("system", ""), prompt)
        out = {"id": "msg_stub11", "type": "message", "role": "assistant",
               "model": body["model"],
               "content": [{"type": "text", "text": text}],
               "stop_reason": "end_turn", "stop_sequence": None,
               "usage": {"input_tokens": len(prompt.split()),
                         "output_tokens": len(text.split())}}
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 8811), Handler).serve_forever()
