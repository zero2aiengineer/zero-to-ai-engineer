"""Replay each scene's REPL lines through code.InteractiveConsole and
print exactly what Python shows."""
import code, io, sys, contextlib

SCENES = {
 "paste": [
  'open("receipt.png").read()',
 ],
 "bytes": [
  'import json',
  'data = open("receipt.png", "rb").read()',
  'data[:4], len(data)',
  'json.dumps({"data": data})',
 ],
 "b64": [
  'from pantry import *',
  's = b64("receipt.png")',
  's[:12], len(s)',
  'json.dumps({"data": s})[:22]',
 ],
 "block": [
  'block = image_block("receipt.png")',
  'block["source"]["media_type"]',
  'Q',
  'ask(block, Q)',
 ],
 "pdf": [
  'doc = pdf_block("pantry.pdf")',
  'doc["source"]["media_type"]',
  'ask(doc, "What is on this list?")',
 ],
 "url": [
  'link = "https://example.com/pantry.pdf"',
  'b = url_block("document", link)',
  'b["type"], b["source"]["type"]',
  'ask(b, Q)',
 ],
 "imgtok": [
  'img_tokens(600, 800)',
  'img_tokens(1000, 1000)',
  'count(block, Q)',
 ],
 "pdftok": [
  'lo, hi = 1_500, 3_000 + 1_568',
  'pages = 10',
  'pages * lo, pages * hi',
  'round(pages * hi * 1.80 / 1_000_000, 3)',
 ],
 "shrink": [
  'from PIL import Image',
  'img = Image.open("photo.png")',
  'img.size, img_tokens(*img.size)',
  'img.thumbnail((1000, 1000))',
  'img.size, img_tokens(*img.size)',
 ],
}

con = code.InteractiveConsole({})
for name, lines in SCENES.items():
    print("=====", name)
    for line in lines:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            con.push(line)
        print(">>> " + line)
        sys.stdout.write(buf.getvalue())
