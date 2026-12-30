"""Local stub of the Messages API on 127.0.0.1. Hand-written example replies only."""
import json, sys
from http.server import BaseHTTPRequestHandler, HTTPServer

# example replies (hand-written, not from any model)
REPLIES = {
    ("none", "What can I cook tonight?"):
        "Great question! How about a mushroom risotto, a Thai green curry or fresh pasta with pesto? I can write a shopping list too.",
    ("role", "What can I cook?"):
        "Happy to help in the kitchen! Tell me what is in your pantry and I will suggest a dish.",
    ("rules", "Do we have flour?"):
        "I can't see a pantry list, so I can't tell.",
    ("full", "Do we have flour?"):
        "No, there is no flour on the pantry list.",
    ("full", "What can I cook?"):
        "You have eggs and rice, so egg fried rice works.",
    ("full", "Tell me all about eggs."):
        "You have 12 eggs at USD 3.20. Eggs are versatile: boil, fry, scramble or poach them, bake with them, or add them to fried rice. They keep well in the fridge for a few weeks, so plan a few meals around them.",
}

class H(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        open("last_request.json", "w").write(json.dumps(body, indent=2))
        system = body.get("system")
        if not system: kind = "none"
        elif "<pantry>" in system: kind = "full"
        elif "Answer only" in system: kind = "rules"
        else: kind = "role"
        q = body["messages"][-1]["content"]
        text = REPLIES.get((kind, q), "(no example reply written)")
        out = {
            "id": "msg_example01", "type": "message", "role": "assistant",
            "model": body["model"],
            "content": [{"type": "text", "text": text}],
            "stop_reason": "end_turn", "stop_sequence": None,
            "usage": {"input_tokens": 0, "output_tokens": 0},  # example values
        }
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)
    def log_message(self, *a): pass

HTTPServer(("127.0.0.1", int(sys.argv[1])), H).serve_forever()
