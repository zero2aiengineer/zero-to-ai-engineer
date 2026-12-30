"""A local stand-in for the Messages API. Runs on 127.0.0.1 only.
It returns hand-written replies in the documented response shape,
so no paid API is ever called. Every reply is an example reply."""
import json, math, sys
from http.server import BaseHTTPRequestHandler, HTTPServer

def text_of(content):
    if isinstance(content, str):
        return content
    return " ".join(b.get("text", "") for b in content if b.get("type") == "text")

def reply_for(messages):
    seen = " ".join(text_of(m["content"]) for m in messages).lower()
    last = text_of(messages[-1]["content"]).lower()
    has_list = "pantry:" in seen
    if "how many eggs" in last and has_list:
        return "You have 12 eggs."
    if "cost" in last:
        if has_list and "eggs" in seen:
            return "The 12 eggs cost USD 3.20."
        return "Which item do you mean? I can't see a list."
    if "milk" in last and has_list:
        return "You have 2 milk, for USD 1.10."
    if "rice" in last and has_list:
        return "You have 1 rice, for USD 4.50."
    return "I'm not sure. Could you say more?"

class H(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        if self.path.split("?")[0] != "/v1/messages":
            self.send_response(404); self.end_headers(); return
        msgs = body["messages"]
        text = reply_for(msgs)
        chars = sum(len(text_of(m["content"])) for m in msgs)
        out = {
            "id": "msg_example01", "type": "message", "role": "assistant",
            "content": [{"type": "text", "text": text}],
            "model": body["model"], "stop_reason": "end_turn", "stop_sequence": None,
            # example token counts: about 4 characters per token, not a real tokeniser
            "usage": {"input_tokens": math.ceil(chars / 4), "output_tokens": math.ceil(len(text) / 4)},
        }
        data = json.dumps(out).encode()
        with open("requests.log", "a") as f:
            f.write(json.dumps({"path": self.path, "headers": {k.lower(): v for k, v in self.headers.items() if k.lower() in ("anthropic-version", "content-type")}, "body": body}) + "\n")
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers(); self.wfile.write(data)
    def log_message(self, *a): pass

if __name__ == "__main__":
    HTTPServer(("127.0.0.1", int(sys.argv[1])), H).serve_forever()
