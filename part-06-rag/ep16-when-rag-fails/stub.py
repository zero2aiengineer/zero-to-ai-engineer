"""A local stand-in for the Messages API on 127.0.0.1:8816.

It never calls a real model. It returns hand-written EXAMPLE replies,
chosen by the question and by which help pages are in the prompt, in the
documented response shape. Token counts are example values (words here)."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer


def reply(text):
    q = text.rsplit("Question:", 1)[-1]
    if "UK delivery take" in q:
        return "Standard UK delivery takes 3-5 working days."
    if "Sundays" in q:
        return "Yes, we deliver at weekends."
    if "Spain" in q:
        if "7-14 working days" in text:
            return "International delivery takes 7-14 working days."
        return "Delivery takes 3-5 working days."
    if "paperback" in q:
        return "You have 14 days to return a paperback."
    if "as a table" in q:
        return ("UK: GBP 3.99, free over GBP 25.\n"
                "International: from GBP 9.99.")
    if "return something" in q:
        return "You can return items within 30 days."
    if "key points" in q:
        return ("Gift cards come in GBP 10, 25 and 50.\n"
                "They are valid for 24 months.")
    return "Sorry, I don't know."


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        text = body["messages"][-1]["content"]
        out_text = reply(text)
        out = {
            "id": "msg_stub16", "type": "message", "role": "assistant",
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
    HTTPServer(("127.0.0.1", 8816), Handler).serve_forever()
