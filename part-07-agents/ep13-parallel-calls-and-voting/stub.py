"""A local stand-in for the Messages API on 127.0.0.1:8813 (Agents #13).

It never calls a real model. It returns hand-written "example replies" in
the documented Messages response shape. The system prompt names the job
("order", "stock", "returns", "screen", "classify"). Every call waits a
made-up 0.8 s, so timing differences are visible; real calls take
however long they take. Token counts are example values (word counts),
not real tokeniser counts.
"""
import json, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

DELAY = 0.8  # made-up delay per call, in seconds

SECTION = {  # example replies, one per section
    "order": "BK-1003 (Maps of the Sea) was dispatched and is on its way.",
    "stock": "The Long Tide is out on 2027-02-14; your pre-order is safe.",
    "returns": "Unused books can be returned within 30 days for a refund.",
}
# example replies for voting: reasoning, then a final answer line
WHY = {
    "damaged": "The book was harmed on the way. Answer: damaged",
    "wrong_item": "Not the copy that was ordered. Answer: wrong_item",
    "other": "It fits no category well. Answer: other",
}
VOTES = {  # the order replies come out in, per message (cycles)
    "crushed": ["wrong_item", "damaged", "damaged", "other", "damaged",
                "wrong_item", "damaged", "damaged"],
    "large print": ["wrong_item", "damaged", "damaged", "wrong_item",
                    "other"],
}
SEEN = {k: 0 for k in VOTES}
LOCK = threading.Lock()


def reply(system, prompt):
    if system in SECTION:
        return SECTION[system]
    if system == "screen":
        if "address" in prompt:
            return "flag: asks for another customer's personal data"
        return "ok"
    if system == "classify":
        key = next(k for k in VOTES if k in prompt)
        with LOCK:
            i = SEEN[key]; SEEN[key] += 1
        return WHY[VOTES[key][i % len(VOTES[key])]]
    return "Sorry, I can't help with that."


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        prompt = body["messages"][-1]["content"]
        text = reply(body.get("system", ""), prompt)
        time.sleep(DELAY)
        out = {"id": "msg_stub13", "type": "message", "role": "assistant",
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
    ThreadingHTTPServer(("127.0.0.1", 8813), Handler).serve_forever()
