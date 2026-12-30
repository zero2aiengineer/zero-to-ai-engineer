"""A local stand-in for the Messages API on 127.0.0.1:8809 (Production #9).

It never calls a real model. Each reply is a hand-written "example reply"
in the documented response shape: the first sentence of the first help
page in the prompt. Token counts are EXAMPLE values (one word = one
"token"). It waits a made-up 0.25 s per call to stand in for model time.
"""
import json, re, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

CALLS = [0]


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        prompt = body["messages"][-1]["content"]
        page = re.search(r"PAGE \S+: (.+?\.)", prompt).group(1)
        time.sleep(0.25)                      # made-up model latency
        CALLS[0] += 1
        text = page
        out = {"id": f"msg_ex{CALLS[0]:04d}", "type": "message",
               "role": "assistant", "model": body["model"],
               "content": [{"type": "text", "text": text}],
               "stop_reason": "end_turn", "stop_sequence": None,
               "usage": {"input_tokens": len(prompt.split()),
                         "output_tokens": len(text.split())}}
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8809), Handler).serve_forever()
