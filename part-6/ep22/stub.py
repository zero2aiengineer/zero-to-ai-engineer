"""A local stand-in for the Messages API on 127.0.0.1:8822 (RAG #22).

It never calls a real model. It returns hand-written EXAMPLE replies,
chosen by the question and by which note chunks are in the prompt, in the
documented Messages response shape. Token counts are example values."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer


def reply(prompt):
    q = prompt.rsplit("Question:", 1)[-1]
    if "fuse" in q and 'id="rag-hybrid#rrf"' in prompt:
        return ("Add 1 / (k + rank) from each list [rag-hybrid#rrf].\n"
                "It fuses ranks, not scores [rag-hybrid#rrf].")
    if "fuse" in q and 'id="rag-hybrid-draft#rrf"' in prompt:
        return "Add the two scores together [rag-hybrid-draft#rrf]."
    return "I don't know."


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        text = body["messages"][-1]["content"]
        out_text = reply(text)
        out = {
            "id": "msg_stub22", "type": "message", "role": "assistant",
            "model": body["model"],
            "content": [{"type": "text", "text": out_text}],
            "stop_reason": "end_turn", "stop_sequence": None,
            "usage": {"input_tokens": len(text.split()),
                      "output_tokens": len(out_text.split())},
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
    HTTPServer(("127.0.0.1", 8822), Handler).serve_forever()
