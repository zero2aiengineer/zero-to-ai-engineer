"""A local stand-in for the Messages API on 127.0.0.1:18947.

It never calls a real model. "model-a", "model-b" and "model-c" are
made-up names. Replies are hand-written "example replies" in the
documented response shape. Token counts are example values (60 in,
4 out for every call). Each model sleeps a made-up delay so the
timing code has something to measure: 0.8 s, 0.4 s, 0.2 s.
"""
import json, time
from http.server import BaseHTTPRequestHandler, HTTPServer

RIGHT = {
    "How many eggs are there?": "12",
    "How many cartons of milk?": "2",
    "What does the rice line cost?": "4.50",
    "What did the pantry cost in total?": "8.80",
    "Which line costs the most?": "Rice",
    "How many units in total?": "15",
    "How much flour is left?": "NOT IN LIST",
    "What does one egg cost?": "0.27",
    "What do the eggs and milk cost?": "4.30",
    "Which item has the most units?": "eggs",
}
WRONG = {  # made-up mistakes per model
    "model-a": {},
    "model-b": {"What does one egg cost?": "0.26"},
    "model-c": {"What did the pantry cost in total?": "45.10",
                "How much flour is left?": "About 1 kg.",
                "What does one egg cost?": "0.26"},
}
DELAY = {"model-a": 0.8, "model-b": 0.4, "model-c": 0.2}


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        text = body["messages"][-1]["content"]
        model = body["model"]
        q = next((k for k in RIGHT if k in text), None)
        reply = WRONG[model].get(q, RIGHT.get(q, "NOT IN LIST"))
        time.sleep(DELAY[model])
        out = {
            "id": "msg_stub15",
            "type": "message",
            "role": "assistant",
            "model": model,
            "content": [{"type": "text", "text": reply}],
            "stop_reason": "end_turn",
            "stop_sequence": None,
            "usage": {"input_tokens": 60, "output_tokens": 4},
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
    HTTPServer(("127.0.0.1", 18947), Handler).serve_forever()
