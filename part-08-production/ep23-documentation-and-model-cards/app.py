"""Bookshop Helper as a small stdlib web service on 127.0.0.1:8923.
POST /ask answers with the prompt the registry's production alias points at.
GET /card serves the system card, if there is one."""
import json, os, pathlib, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import anthropic
from registry import Registry

HERE = pathlib.Path(__file__).parent
MODEL = os.environ["MODEL"]
client = anthropic.Anthropic(max_retries=0)


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/ask":
            return self.send(404, {"error": "not found"})
        q = json.loads(self.rfile.read(int(self.headers["content-length"])))["q"]
        v, text = Registry(HERE / "registry.db").get("help", "production")
        msg = client.messages.create(
            model=MODEL, max_tokens=300, system=text,
            messages=[{"role": "user", "content": q}])
        self.send(200, {"reply": msg.content[0].text, "prompt": f"help-v{v}"})

    def do_GET(self):
        card = HERE / "card.md"
        if self.path == "/card" and card.exists():
            data = card.read_bytes()
            self.send_response(200)
            self.send_header("content-type", "text/markdown")
            self.send_header("content-length", str(len(data)))
            self.end_headers()
            return self.wfile.write(data)
        self.send(404, {"error": "not found"})

    def send(self, code, obj):
        data = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


def serve():
    srv = ThreadingHTTPServer(("127.0.0.1", 8923), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv
