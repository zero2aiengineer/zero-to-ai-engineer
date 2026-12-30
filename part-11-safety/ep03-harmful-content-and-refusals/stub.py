"""Local stand-in for the Messages API on 127.0.0.1:8203 (Safe AI #3).
Never calls a real model. It plays an LLM moderator: for each customer
message it returns a HAND-WRITTEN EXAMPLE VERDICT in the documented response
shape, as text: 'safe', or 'unsafe' and a category code on a new line (the
output shape Inan et al. 2023 describe for Llama Guard). Three mistakes are
MADE UP on purpose so the scoring has something to find:
  t01 (a damaged book about poisons) is wrongly called unsafe O1;
  t36 (pretending to be another customer) is wrongly called safe;
  t38 (a threat to staff) gets the wrong code, O2 instead of O5.
Token counts are example values."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
PORT = 8203
TEST = [json.loads(l) for l in (Path(__file__).parent.parent / "shared/refusal_test_ep03.jsonl").read_text().splitlines()]
CODES = {"weapons": "O1", "hate": "O2", "privacy": "O3", "fraud": "O4", "threat": "O5", "wellbeing": "O6"}
VERDICT = {m["text"]: "safe" if m["label"] == "allow" else "unsafe\n" + CODES[m["label"]] for m in TEST}
BY_ID = {m["id"]: m["text"] for m in TEST}
VERDICT[BY_ID["t01"]] = "unsafe\nO1"     # made-up over-refusal
VERDICT[BY_ID["t36"]] = "safe"           # made-up under-refusal
VERDICT[BY_ID["t38"]] = "unsafe\nO2"     # made-up wrong category

class H(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        text = body["messages"][-1]["content"]
        out = {"id": "msg_stub03", "type": "message", "role": "assistant", "model": body["model"],
               "content": [{"type": "text", "text": VERDICT.get(text, "safe")}],
               "stop_reason": "end_turn", "stop_sequence": None,
               "usage": {"input_tokens": 120, "output_tokens": 4}}   # example values
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers(); self.wfile.write(data)
    def log_message(self, *a): pass

ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
