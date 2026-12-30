"""A local stand-in for the Messages API on 127.0.0.1:8103 (See and Hear #3).

It never calls a real model and never really reads the PDF or the chart.
It returns hand-written "example replies" in the documented response shape:
  - a document block whose pages all have a text layer: an example reply with
    the invoice fields copied correctly;
  - a document block with a page that has NO text layer (our scan): an example
    reply that MISREADS one amount (made up, to test our totals check);
  - an image block (our chart): an example reply that reads the bars, with one
    bar misread (made up, to show why chart numbers need checking).
Token counts are example values only.
"""
import base64, io, json, sys, pathlib
from http.server import BaseHTTPRequestHandler, HTTPServer
from decimal import Decimal
from pypdf import PdfReader
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from data import SUPPLIER, INVOICE_NO, LINES

def fields(misread=False):
    rows = []
    for t, q, p in LINES:
        a = str((Decimal(p) * q).quantize(Decimal("0.01")))
        if misread and t == "Kite Weather":
            a = "48.20"                      # 43.20 misread as 48.20
        rows.append({"title": t, "qty": q, "unit": p, "amount": a})
    return {"supplier": SUPPLIER, "invoice_number": INVOICE_NO,
            "lines": rows, "total": "700.10"}

CHART = {"Fiction": [38, 42, 51, 64, 77], "Children": [29, 31, 40, 41, 58],
         "Cookery": [12, 15, 14, 19, 26]}     # Children 14 Dec misread: 41
LAST = {}

class Handler(BaseHTTPRequestHandler):
    def send(self, code, obj):
        data = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self.send(200, LAST)

    def do_POST(self):
        size = int(self.headers["content-length"])
        body = json.loads(self.rfile.read(size))
        blocks = body["messages"][-1]["content"]
        LAST.clear()
        LAST.update({"body_bytes": size, "order": [b["type"] for b in blocks],
                     "media_types": [b["source"]["media_type"] for b in blocks if "source" in b]})
        doc = next((b for b in blocks if b["type"] == "document"), None)
        if doc:
            pdf = PdfReader(io.BytesIO(base64.b64decode(doc["source"]["data"])))
            scanned = any(not p.extract_text().strip() for p in pdf.pages)
            reply = fields(misread=scanned)
        else:
            reply = CHART
        self.send(200, {"id": "msg_stub03", "type": "message", "role": "assistant",
            "model": body["model"],
            "content": [{"type": "text", "text": json.dumps(reply)}],
            "stop_reason": "end_turn", "stop_sequence": None,
            "usage": {"input_tokens": 4200, "output_tokens": 610}})  # example values

    def log_message(self, *a):
        pass

HTTPServer(("127.0.0.1", 8103), Handler).serve_forever()
