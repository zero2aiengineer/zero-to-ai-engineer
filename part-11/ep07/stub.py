"""Local stand-in for the Messages API on 127.0.0.1:8207 (Safe AI #7).
Never calls a real model. Every reply is a hand-written EXAMPLE REPLY in the
documented response shape, built from the <TOKENS> it receives, so we can test
the round trip: pseudonymise -> 'model' -> restore. It also saves the last
request body to last_request.json, to show exactly what left our app.
Token counts are example values."""
import json, pathlib, re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
PORT = 8207
HERE = pathlib.Path(__file__).parent
def reply_for(text):
    t = dict.fromkeys(re.findall(r"<([A-Z]+)_\d+>", text))
    toks = {k: re.search(rf"<{k}_\d+>", text)[0] for k in t}
    oid = re.search(r"BK-\d{4}", text)
    out = f"Thanks, {toks['NAME']}." if "NAME" in toks else "Thanks."
    if "POSTCODE" in toks and oid: out += f" {oid[0]} will go to {toks['POSTCODE']}."
    if "EMAIL" in toks: out += f" We'll confirm to {toks['EMAIL']}."
    if "card removed" in text: out += " Please never send card numbers in chat."
    return out
class H(BaseHTTPRequestHandler):
    def do_POST(self):
        raw = self.rfile.read(int(self.headers["content-length"]))
        (HERE / "last_request.json").write_bytes(raw)
        body = json.loads(raw)
        txt = reply_for(body["messages"][-1]["content"])
        out = {"id": "msg_stub07", "type": "message", "role": "assistant", "model": body["model"],
               "content": [{"type": "text", "text": txt}], "stop_reason": "end_turn",
               "stop_sequence": None, "usage": {"input_tokens": 60, "output_tokens": 25}}
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers(); self.wfile.write(data)
    def log_message(self, *a): pass
ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
