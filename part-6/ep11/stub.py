"""A local stand-in for the Messages API on 127.0.0.1:8811.

It never calls a real model. It returns hand-written EXAMPLE contexts
(for context prompts, looked up by chunk number in contexts.json) and
hand-written EXAMPLE replies (for answer prompts), in the documented
response shape. Token counts are example values (words here)."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from split import by_size

HERE = Path(__file__).parent
CTX = json.loads((HERE / "contexts.json").read_text())
terms = (HERE / "terms-of-sale.md").read_text().split("---", 2)[2].strip()
PARTS = by_size(terms, 60)


def reply(text):
    if "<chunk>" in text:
        chunk = text.split("<chunk>\n", 1)[1].split("\n</chunk>", 1)[0]
        return CTX[str(PARTS.index(chunk))]
    q = text.rsplit("Question:", 1)[-1]
    if "standard UK delivery" in q:
        if "3 to 5 working days" in text:
            return "3 to 5 working days from dispatch."
        return "The terms do not say how long it takes."
    if "spell my name" in q:
        if "wrongly, we print a new copy" in text:
            return "We print a new copy free of charge."
        return "You can send it back, as the name is wrong."
    return "I am not sure."


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        text = body["messages"][-1]["content"]
        out_text = reply(text)
        out = {
            "id": "msg_stub11", "type": "message", "role": "assistant",
            "model": body["model"],
            "content": [{"type": "text", "text": out_text}],
            "stop_reason": "end_turn", "stop_sequence": None,
            "usage": {"input_tokens": len(text.split()),
                      "output_tokens": len(out_text.split())},
        }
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
