"""Local stand-ins on 127.0.0.1 (See and Hear #7). Nothing here calls a real service.

POST /v1/text:synthesize
    Same request and response shape as Google Cloud Text-to-Speech's
    text:synthesize (input, voice, audioConfig -> audioContent, base64).
    The "example reply" audio is made right here by macOS `say`, not by any
    hosted model. Only LINEAR16 (16-bit PCM in a WAV file) is supported.
GET /whole and GET /stream   (a toy, not a real service)
    The audio of long.txt, made by `say` once at start-up, sent at a MADE-UP
    pace of 4 seconds of audio per second of waiting:
      /whole  waits until all of it is "made", then sends one body;
      /stream sends each 0.5 s piece as soon as it is "made" (chunked).
"""
import base64, json, os, subprocess, sys, time, wave
from http.server import BaseHTTPRequestHandler, HTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
PORT = int(os.environ["STUB_PORT"])
PACE = 4.0                  # made-up: seconds of audio made per second
RATE = 16000                # samples per second for the toy stream
LAST = {}


def say_wav(text, path, rate):
    subprocess.run(["say", "-v", "Daniel", "-o", path,
                    f"--data-format=LEI16@{rate}", text], check=True)
    with wave.open(path) as w:
        return w.readframes(w.getnframes())


TOY = say_wav(open(os.path.join(HERE, "long.txt")).read().strip(),
              os.path.join(HERE, "toy.wav"), RATE)
PIECE = RATE * 2 // 2       # bytes in 0.5 s of 16-bit mono audio


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        LAST.clear(); LAST.update(body)
        json.dump(body, open(os.path.join(HERE, "last_request.json"), "w"), indent=1)
        cfg = body["audioConfig"]
        assert cfg["audioEncoding"] == "LINEAR16"
        rate = cfg.get("sampleRateHertz", 24000)
        path = os.path.join(HERE, "reply_made.wav")
        say_wav(body["input"]["text"], path, rate)
        data = json.dumps({"audioContent":                   # example reply
                           base64.b64encode(open(path, "rb").read()).decode()}).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        t0 = time.perf_counter()
        made = lambda n: t0 + n / (RATE * 2) / PACE   # when n bytes are "made"
        if self.path == "/whole":
            time.sleep(max(0, made(len(TOY)) - time.perf_counter()))
            self.send_response(200)
            self.send_header("content-type", "audio/L16")
            self.send_header("content-length", str(len(TOY)))
            self.end_headers()
            self.wfile.write(TOY)
            return
        self.send_response(200)
        self.send_header("content-type", "audio/L16")
        self.send_header("transfer-encoding", "chunked")
        self.end_headers()
        for i in range(0, len(TOY), PIECE):
            piece = TOY[i:i + PIECE]
            time.sleep(max(0, made(i + len(piece)) - time.perf_counter()))
            self.wfile.write(b"%x\r\n%s\r\n" % (len(piece), piece))
            self.wfile.flush()
        self.wfile.write(b"0\r\n\r\n")

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    print("toy audio", round(len(TOY) / (RATE * 2), 2), "s", flush=True)
    HTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
