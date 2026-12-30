"""Local stand-in for the Messages API on 127.0.0.1. Never calls a real model.
Returns hand-written EXAMPLE REPLIES in the documented response shape.
Token counts are example values (one word = one 'token'), not real tokeniser counts."""
import json, sys
from http.server import BaseHTTPRequestHandler, HTTPServer

def pick(system, text):
    if "JSON" in system:
        if "BK-1004" in text:
            return '{"label": "orders", "reply": "BK-1004 is on its way."}'
        return '{"label": "shipping", "reply": "We ship to France."}'
    if "Help page" in text and "return" in text:
        return "Within 30 days of delivery, unused, for a full refund."
    if "return" in text:
        return "You can return books within 14 days of delivery."
    if "BK-1004" in text:
        return "Your order BK-1004 is on its way!"
    return "Sorry, I am not sure."

class H(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        system = body.get("system", "")
        text = body["messages"][-1]["content"]
        reply = pick(system, text)
        out = {"id": "msg_stub01", "type": "message", "role": "assistant",
               "model": body["model"], "content": [{"type": "text", "text": reply}],
               "stop_reason": "end_turn", "stop_sequence": None,
               "usage": {"input_tokens": len((system + " " + text).split()),
                         "output_tokens": len(reply.split())}}
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)
    def log_message(self, *a): pass

if __name__ == "__main__":
    HTTPServer(("127.0.0.1", int(sys.argv[1])), H).serve_forever()
