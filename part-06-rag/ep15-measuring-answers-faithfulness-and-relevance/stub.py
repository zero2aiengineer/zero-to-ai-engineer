"""A local stand-in for the Messages API on 127.0.0.1:8815.
It never calls a model. It returns hand-written EXAMPLE verdicts and
EXAMPLE questions from replies_ep15.json, in the documented response shape.
Token counts are example values (words here)."""
import json, re
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

D = json.loads((Path(__file__).parent / "replies_ep15.json").read_text())

def reply(text):
    if text.startswith("Consider the context"):
        out = []
        for i, c in re.findall(r"^(\d+)\. (.+)$", text.split("Statements:")[1], re.M):
            why, v = D["verdicts"][c]
            out.append(f"{i}. {why} Verdict: {v}")
        return "\n".join(out)
    if text.startswith("Generate"):
        a = text.split("Answer: ", 1)[1].strip()
        key = next(k for k, r in D["replies"].items() if r == a)
        return "\n".join(D["questions"][key])
    return "I am not sure."

class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        text = body["messages"][-1]["content"]
        t = reply(text)
        out = {"id": "msg_stub15", "type": "message", "role": "assistant",
               "model": body["model"], "content": [{"type": "text", "text": t}],
               "stop_reason": "end_turn", "stop_sequence": None,
               "usage": {"input_tokens": len(text.split()), "output_tokens": len(t.split())}}
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)
    def log_message(self, *a):
        pass

HTTPServer(("127.0.0.1", 8815), Handler).serve_forever()
