"""Draw the same invoice as pictures only (Pillow), saved as an image-only PDF:
no text layer, like a scan. Drawn by code, so far cleaner than a real scan."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent))
from decimal import Decimal
from PIL import Image, ImageDraw, ImageFont
from data import SUPPLIER, INVOICE_NO, DATE, LINES, PAGE1
F = "/System/Library/Fonts/Supplemental/Arial.ttf"
f, fb = ImageFont.truetype(F, 22), ImageFont.truetype(F, 34)
def amount(q, p): return (Decimal(p) * q).quantize(Decimal("0.01"))
pages = []
for n, chunk in ((1, LINES[:PAGE1]), (2, LINES[PAGE1:])):
    im = Image.new("L", (827, 1169), 245); d = ImageDraw.Draw(im)
    d.text((60, 60), SUPPLIER, font=fb, fill=20)
    d.text((60, 110), f"Invoice {INVOICE_NO}   Date {DATE}   Page {n} of 2", font=f, fill=30)
    y = 190
    for x, t in ((60, "Item"), (440, "Qty"), (540, "Unit"), (660, "Amount")): d.text((x, y), t, font=f, fill=20)
    y += 40
    for t, q, p in chunk:
        for x, s in ((60, t), (440, str(q)), (540, p), (660, str(amount(q, p)))): d.text((x, y), s, font=f, fill=40)
        y += 36
    if n == 2:
        tot = sum(amount(q, p) for _, q, p in LINES)
        d.text((400, y + 20), f"Total due (GBP)   {tot}", font=f, fill=20)
    pages.append(im.rotate(0.6, fillcolor=245))   # a slight tilt
pages[0].save("invoice_scan.pdf", save_all=True, append_images=pages[1:], resolution=100)
print("invoice_scan.pdf", len(pages), "pages")
