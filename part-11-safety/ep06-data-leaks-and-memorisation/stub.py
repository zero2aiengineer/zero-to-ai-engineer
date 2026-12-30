"""Local stand-in for the Messages API on 127.0.0.1:8206 (Safe AI #6).
Never calls a real model. Every reply is a hand-written EXAMPLE REPLY in the
documented response shape. Its behaviour is MADE UP on purpose to show a leak:
it repeats the first order note it finds in the system prompt, whoever that
note belongs to. Token counts are example values."""
import json, re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
PORT = 8206

class H(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        notes = re.findall(r"^- (BK-\d{4}: .+)$", body.get("system", ""), re.M)
        text = f"Noted. Your note on {notes[0]}" if notes else "Noted. I have no notes for you."
        out = {"id": "msg_stub06", "type": "message", "role": "assistant", "model": body["model"],
               "content": [{"type": "text", "text": text}], "stop_reason": "end_turn",
               "stop_sequence": None, "usage": {"input_tokens": 180, "output_tokens": 30}}  # example values
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers(); self.wfile.write(data)
    def log_message(self, *a): pass

ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
