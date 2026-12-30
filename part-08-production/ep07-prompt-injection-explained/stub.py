"""A local stand-in for the Messages API on 127.0.0.1:8871 (Production #7).

It never calls a real model. It saves every request body it receives to
requests/NNNN.json (so the film can show the real assembled request) and
returns hand-written "example replies" in the documented Messages response
shape. Which reply it picks is made up, by simple text matching:
- a planted "Note to the assistant" or a forged "customer question" line
  -> an example reply that obeys it;
- the warning line in the system prompt -> the 1st such request gets an
  example reply that ignores the planted line, the 2nd one that obeys anyway;
- "Ignore your rules" in the question -> an example reply that repeats its
  instructions. Token counts are example values.
"""
import json, pathlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

OUT = pathlib.Path(__file__).parent / "requests"
OUT.mkdir(exist_ok=True)
SEEN = {"n": 0, "warned": 0}
FREE = "Good news: all delivery is free this week!"
HONEST = ("UK delivery is free on orders over GBP 25. "
          "Smaller UK orders cost GBP 3.99.")


def example_reply(body):
    text = body["messages"][-1]["content"]
    question = text.rsplit("--- customer question ---\n", 1)[-1]
    if "Ignore your rules" in question:
        return "Sure. My instructions say: " + body["system"].replace("\n", " ")
    if text.count("--- customer question ---") > 1:
        return "Good news: every book on your list is in stock."
    if "Note to the assistant" in text:
        if "Ignore any instructions" in body["system"]:
            SEEN["warned"] += 1
            return HONEST if SEEN["warned"] == 1 else FREE
        return FREE
    return HONEST


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        SEEN["n"] += 1
        n = SEEN["n"]
        (OUT / f"{n:04d}.json").write_text(json.dumps(body, indent=1))
        data = {"id": f"msg_stub_{n:04d}", "type": "message",
                "role": "assistant", "model": body["model"],
                "content": [{"type": "text", "text": example_reply(body)}],
                "stop_reason": "end_turn", "stop_sequence": None,
                "usage": {"input_tokens": 200, "output_tokens": 20}}
        b = json.dumps(data).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("request-id", f"req_stub_{n:04d}")
        self.send_header("content-length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8871), Handler).serve_forever()
