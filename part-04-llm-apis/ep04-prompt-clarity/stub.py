"""A local stand-in for the Messages API on 127.0.0.1.

It never calls a real model. It returns hand-written "example replies"
in the documented response shape (id, type, role, content, stop_reason,
stop_sequence, usage). Token counts are example values: one word = one
"token" here, which is NOT how real tokenisers count.
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

# (words that must all appear in the user message, example reply)
REPLIES = [
    (["flour", "NOT IN LIST"], "NOT IN LIST"),
    (["flour"], "You have about 1 kg of flour left."),
    (["only the number"], "8.80"),
    (["shopper"], "You spent USD 8.80 on eggs, milk and rice."),
    (["whole line"], "The pantry cost USD 8.80 in total."),
    (["Add up"], "The total is USD 45.10."),
    (["Tell me about"],
     "## Your pantry\n- **Eggs:** 12, great for baking!\n"
     "- **Milk:** 2 cartons\n- **Rice:** 1 bag\n"
     "Would you like some recipe ideas?"),
]


def pick(text):
    for need, reply in REPLIES:
        if all(w in text for w in need):
            return reply
    return "I am not sure what you would like."


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        text = body["messages"][-1]["content"]
        words = pick(text).split(" ")
        stop = "end_turn"
        if len(words) > body["max_tokens"]:
            words, stop = words[: body["max_tokens"]], "max_tokens"
        out = {
            "id": "msg_stub01",
            "type": "message",
            "role": "assistant",
            "model": body["model"],
            "content": [{"type": "text", "text": " ".join(words)}],
            "stop_reason": stop,
            "stop_sequence": None,
            "usage": {"input_tokens": len(text.split()),
                      "output_tokens": len(words)},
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
