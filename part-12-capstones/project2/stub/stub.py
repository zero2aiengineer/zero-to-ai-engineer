"""A local stand-in for the Messages API (Capstone #5). It never calls a real model.

POST /v1/messages: finds which test invoice was sent (sha256 of the image bytes for a scan; the text for a
text PDF) and returns its hand-written "example reply" from replies_ep05.json as JSON text, in the
documented response shape. It does not read the image. On a document's first tries it can send the errors
listed in faults.json (529 overloaded, 429 with retry-after, 500), in the documented error shape.
usage (example values): input = ceil(w/28) * ceil(h/28) image tokens (the documented formula) + 400 for
the prompt and schema, or for text about 1 token per 4 characters + 400; output = 350.
GET /_log returns what each request carried (no document text). Bind: 127.0.0.1 only.
Episode 6 adds, all optional and off by default (so episode 5 runs exactly as before):
STUB_SETS (default "testset"; e.g. "testset,holdout"), replies_ep06.json and faults_ep06.json when present,
and STUB_DELAY: a MADE-UP wait in seconds before each answer, so throughput is not measured at zero latency.
"""
import base64, hashlib, io, json, math, os, pathlib, re, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from PIL import Image
from pypdf import PdfReader

HERE = pathlib.Path(__file__).resolve().parent
SETS = [HERE.parent / d for d in os.environ.get("STUB_SETS", "testset").split(",")]
REPLIES, FAULTS = {}, {}
for name in ("replies_ep05.json", "replies_ep06.json"):
    if (HERE / name).exists():
        REPLIES.update(json.loads((HERE / name).read_text())["replies"])
for name in ("faults.json", "faults_ep06.json"):
    if (HERE / name).exists():
        FAULTS.update({k: v for k, v in json.loads((HERE / name).read_text()).items() if not k.startswith("_")})
DELAY = float(os.environ.get("STUB_DELAY", "0"))       # made-up latency, seconds
TYPES = {429: "rate_limit_error", 500: "api_error", 529: "overloaded_error"}
MESSAGES = {429: "Rate limit exceeded", 500: "Internal server error", 529: "Overloaded"}   # made-up wording
BY_IMAGE, BY_TEXT = {}, {}
for pdf in sorted(p for d in SETS for p in d.glob("*.pdf")):
    page = PdfReader(pdf).pages[0]
    text = page.extract_text() or ""
    if text.strip():
        BY_TEXT[pdf.name] = text
    else:
        BY_IMAGE[hashlib.sha256(page.images[0].data).hexdigest()] = pdf.name
lock, tries, log = threading.Lock(), {}, []
MASK = re.compile(r"\[(?:PHONE|EMAIL)\]|(?<!\d)(?:\+44\s?|0)\d{2,4}\s?\d{3,4}\s?\d{3,4}(?!\d)|[\w.+-]+@[\w-]+(?:\.[\w-]+)+")


def unmask(s):
    return MASK.sub("", s)


def which(blocks):
    for b in blocks:
        if b["type"] == "image":
            raw = base64.b64decode(b["source"]["data"])
            w, h = Image.open(io.BytesIO(raw)).size
            return BY_IMAGE.get(hashlib.sha256(raw).hexdigest()), math.ceil(w / 28) * math.ceil(h / 28)
    text = " ".join(b.get("text", "") for b in blocks)
    name = next((n for n, t in BY_TEXT.items() if t in text), None)
    if name is None:      # episode 6: the pipeline may mask phones and emails first; match without them
        name = next((n for n, t in BY_TEXT.items() if unmask(t) in unmask(text)), None)
    return name, math.ceil(len(text) / 4)


class Handler(BaseHTTPRequestHandler):
    def send(self, code, obj, headers=()):
        data = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        for k, v in headers:
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        with lock:
            self.send(200, {"log": log})

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        if self.path == "/_reset":          # start a new batch: forget tries and the log
            with lock:
                tries.clear(); log.clear()
            return self.send(200, {"ok": True})
        blocks = body["messages"][-1]["content"]
        name, doc_tokens = which(blocks)
        with lock:
            n = tries.get(name, 0)
            tries[name] = n + 1
            rid = f"req_stub{len(log) + 1:03d}"
            plan = FAULTS.get(name, [])
            step = plan[n] if n < len(plan) else "200"
            log.append({"id": rid, "file": name, "try": n + 1, "answer": step.split(":")[0],
                        "blocks": [b["type"] for b in blocks], "system_chars": len(body.get("system", "")),
                        "tools": len(body.get("tools", [])), "format": bool((body.get("output_config") or {}).get("format"))})
        if DELAY:
            time.sleep(DELAY)
        code, _, wait = step.partition(":")
        code = int(code)
        hdrs = [("request-id", rid)]
        if code != 200:
            if wait:
                hdrs.append(("retry-after", wait))
            return self.send(code, {"type": "error", "error": {"type": TYPES[code], "message": MESSAGES[code]},
                                    "request_id": rid}, hdrs)
        reply = REPLIES.get(name)
        out = {"id": f"msg_{rid}", "type": "message", "role": "assistant", "model": body["model"],
               "content": [{"type": "text", "text": json.dumps(reply, ensure_ascii=False)}],
               "stop_reason": "end_turn", "stop_sequence": None,
               "usage": {"input_tokens": doc_tokens + 400, "output_tokens": 350}}
        self.send(200, out, hdrs)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", int(os.environ["STUB_PORT"])), Handler).serve_forever()
