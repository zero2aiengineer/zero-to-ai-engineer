"""A local stand-in for the Messages API on 127.0.0.1:8818 (RAG #18).

It never calls a real model. It returns hand-written EXAMPLE extractions
(extractions_ep18.json), community summaries, partial answers with
example helpfulness scores, and replies (examples_ep18.json), in the
documented Messages response shape. Token counts are example values.
"""
import json, re
from http.server import BaseHTTPRequestHandler, HTTPServer

X = json.load(open("extractions_ep18.json"))
E = json.load(open("examples_ep18.json"))


def reply(prompt):
    if prompt.startswith("Extract entities"):
        pid = re.search(r'<page id="([^"]+)"', prompt).group(1)
        return json.dumps(X[pid])
    if prompt.startswith("Summarise this community"):
        hub = re.search(r"Hub: (.+)", prompt).group(1)
        return E["summaries"][hub]
    if prompt.startswith("Answer the question from this summary"):
        for head, (score, text) in E["partials"].items():
            if "\n\n" + head + ":" in prompt:
                return f"Score: {score}\n{text}"
    if prompt.startswith("Combine these partial answers"):
        return E["final"]
    for word, text in E["vector"].items():
        if word in prompt.split("Question:")[-1]:
            return text
    return "I don't know."


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        prompt = body["messages"][-1]["content"]
        text = reply(prompt)
        out = {
            "id": "msg_stub18", "type": "message", "role": "assistant",
            "model": body["model"], "content": [{"type": "text", "text": text}],
            "stop_reason": "end_turn", "stop_sequence": None,
            "usage": {"input_tokens": len(prompt.split()),
                      "output_tokens": len(text.split())},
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
    HTTPServer(("127.0.0.1", 8818), Handler).serve_forever()
