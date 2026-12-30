"""A local stand-in for the Messages API on 127.0.0.1:8799.

It never calls a real model. It returns hand-written "example replies"
in the documented response shape, chosen by what the prompt contains.
Token counts are example values (one word = one "token" here)."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer


def pick(text):
    q = text.rsplit("Question:", 1)[-1]
    if "personalised book" in q:
        if "Personalised copies are made just for you" in text:
            return "No, unless it is damaged or the name is wrong."
        return "Yes. You have 30 days, with a free label."
    if "spell my name" in q:
        if "wrongly, we print a new copy" in text:
            return "We print a new copy free of charge."
        return "You can send it back, as the name is wrong."
    if "lost gift card" in q:
        if "cannot be replaced if lost" in text:
            return "No. Lost gift cards cannot be replaced."
        return "Yes, we send a replacement free of charge."
    return "I am not sure."


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        text = body["messages"][-1]["content"]
        reply = pick(text)
        out = {
            "id": "msg_stub06", "type": "message", "role": "assistant",
            "model": body["model"],
            "content": [{"type": "text", "text": reply}],
            "stop_reason": "end_turn", "stop_sequence": None,
            "usage": {"input_tokens": len(text.split()),
                      "output_tokens": len(reply.split())},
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
    HTTPServer(("127.0.0.1", 8799), Handler).serve_forever()
