"""Bookshop Helper's media cost calculator (See and Hear #13).
Every price here is MADE UP for the maths; check the provider's pricing page.
Token rules are as the official docs state them (checked 2026-12-25)."""
import math, wave
from pypdf import PdfReader, PdfWriter
from PIL import Image

IN, OUT = 1.80, 9.00      # made-up USD per million input / output tokens
PER_MIN = 0.0047   # made-up USD per audio minute

def usd(tokens, rate=IN):
    return tokens * rate / 1_000_000

def image_tokens(w, h):  # Claude vision docs
    return math.ceil(w / 28) * math.ceil(h / 28)

STANDARD = (1568, 1568)  # long edge, tokens
HIGH = (2576, 4784)      # high-res tier

# Reference implementation from Claude's "Coordinates and bounding boxes"
# docs: the largest aspect-preserving size within both limits.
def resized_size(width, height, max_edge=1568, max_tokens=1568):
    def fits(w, h):
        return (math.ceil(w / 28) * 28 <= max_edge
                and math.ceil(h / 28) * 28 <= max_edge
                and image_tokens(w, h) <= max_tokens)
    if fits(width, height):
        return (width, height)
    if height > width:
        rh, rw = resized_size(height, width, max_edge, max_tokens)
        return (rw, rh)
    aspect = width / height
    lo, hi = 1, width
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if fits(mid, max(round(mid / aspect), 1)):
            lo = mid
        else:
            hi = mid
    return (lo, max(round(lo / aspect), 1))

def photo_tokens(w, h, tier=HIGH):
    return image_tokens(*resized_size(w, h, *tier))

def shrink(path, long_edge):
    im = Image.open(path)
    s = long_edge / max(im.size)
    return im.resize((round(im.width * s), round(im.height * s)))

# Claude PDF docs: text 1,500-3,000 tokens a
# page, plus a page image of at most 1,568
PAGE = 3000 + 1568   # upper-end estimate

def pages(path):
    return len(PdfReader(path).pages)

def keep_pages(src, dst, n):
    w = PdfWriter()
    for page in PdfReader(src).pages[:n]:
        w.add_page(page)
    w.write(dst)

def pdf_tokens(n_pages):
    return n_pages * PAGE

def seconds(path):
    with wave.open(path) as w:
        return w.getnframes() / w.getframerate()

AUDIO_TOK_S = 32          # Gemini audio docs: 32 tokens per second

def rough_text_tokens(text):
    return round(len(text) / 3.5)   # Claude glossary rule of thumb

def frame_tokens(n_frames, w=640, h=360):
    return n_frames * image_tokens(w, h)
