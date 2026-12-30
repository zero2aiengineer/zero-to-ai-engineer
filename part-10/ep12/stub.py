"""Local stand-in for two hosted APIs on 127.0.0.1 (port from STUB_PORT). See and Hear #12.

It never runs a model, never reads the text in an image and never listens to audio.
  POST /v1/messages                 Messages API response shape. It finds which receipt
                                    was sent by the image's SHA-256 and returns that
                                    receipt's hand-written "example reply" from
                                    replies_ep12.json (8 carry planted mistakes).
  POST /v1/audio/transcriptions     shaped like OpenAI's documented transcription endpoint
                                    (multipart `file` + `model`, JSON {"text": ...}); returns
                                    a hand-written example transcript by file name, some
                                    with planted mishearings.
Token counts are example values.
"""
import base64, hashlib, json, os, pathlib
from email.parser import BytesParser
from email.policy import default
from http.server import BaseHTTPRequestHandler, HTTPServer

HERE = pathlib.Path(__file__).parent
REPLIES = json.load(open(HERE / "replies_ep12.json"))["replies"]
BY_HASH = {hashlib.sha256((HERE / "receipts" / n).read_bytes()).hexdigest(): n for n in REPLIES}
HEARD = {  # example transcripts, hand-written; planted mishearings marked
    "v1.wav": "hi order BK-1004 arrived with a torn cover",          # right words, no capitals or commas
    "v2.wav": "Please cancel order BK-1170, I bought it twice.",     # planted: BK-1107 heard as BK-1170
    "v3.wav": "The receipt for night trains show the wrong total.",  # planted: shows -> show
    "v4.wav": "Can I collect order BK-1112 from the work shop on Friday?"}  # planted: York -> work


class Handler(BaseHTTPRequestHandler):
    def send(self, obj):
        data = json.dumps(obj).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        raw = self.rfile.read(int(self.headers["content-length"]))
        if self.path.endswith("/audio/transcriptions"):
            msg = BytesParser(policy=default).parsebytes(
                b"content-type: " + self.headers["content-type"].encode() + b"\r\n\r\n" + raw)
            f = {p.get_param("name", header="content-disposition"): p for p in msg.iter_parts()}["file"]
            return self.send({"text": HEARD.get(f.get_filename(), "")})
        body = json.loads(raw)
        img = next(b for b in body["messages"][-1]["content"] if b["type"] == "image")
        name = BY_HASH[hashlib.sha256(base64.b64decode(img["source"]["data"])).hexdigest()]
        self.send({"id": "msg_stub12", "type": "message", "role": "assistant", "model": body["model"],
                   "content": [{"type": "text", "text": json.dumps(REPLIES[name])}],
                   "stop_reason": "end_turn", "stop_sequence": None,
                   "usage": {"input_tokens": 400, "output_tokens": 90}})

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", int(os.environ["STUB_PORT"])), Handler).serve_forever()
