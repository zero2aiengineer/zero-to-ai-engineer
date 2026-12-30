"""Safe AI #12: machine-readable marks on generated content, read back for real.
The 'generated' cover is drawn by code: a stand-in for an image model's output.
Key and header names are our own; no standard name is assumed.
These marks are plain metadata, not C2PA Content Credentials."""
import json, threading, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from PIL import Image, ImageDraw, PngImagePlugin

MARK = {"ai_generated": "true", "generator": "cover-tool (local stub)",
        "made": "2026-12-24"}


def make_cover(path="cover.png"):
    """Draw a simple 'book cover' (stand-in for a generated image) and mark it."""
    im = Image.new("RGB", (240, 360), (34, 58, 94))
    d = ImageDraw.Draw(im)
    d.rectangle([20, 20, 220, 340], outline=(240, 200, 120), width=4)
    for i in range(6):
        d.ellipse([60 + 12 * i, 120 + 9 * i, 180 - 12 * i, 240 - 9 * i],
                  outline=(240, 200, 120), width=2)
    info = PngImagePlugin.PngInfo()
    for k, v in MARK.items():
        info.add_text(k, v)              # PNG tEXt chunks
    im.save(path, pnginfo=info)
    return path


def read_mark(path):
    return Image.open(path).text         # every tEXt chunk, as a dict


def resave(src, dst):
    """A plain re-save (as many editors and upload pipelines do)."""
    Image.open(src).save(dst)
    return dst


class Reply(BaseHTTPRequestHandler):
    def do_GET(self):
        body = json.dumps({"text": "BK-1001 was delivered on 24 November.",
                           "note": "example reply"}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("AI-Generated", "true")        # our own header name
        self.send_header("AI-Disclosure", "Bookshop Helper, an AI assistant")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass


def serve(port=8212):
    srv = ThreadingHTTPServer(("127.0.0.1", port), Reply)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def fetch(url):
    with urllib.request.urlopen(url) as r:
        h = {k: v for k, v in r.headers.items() if k.startswith("AI-")}
        return r.status, h, json.loads(r.read())
