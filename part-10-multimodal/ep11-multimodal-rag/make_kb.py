"""Draw the three image-only pages of the made-up shop's help centre with Pillow.

delivery_zones.png : a made-up international zones map (zone shown only by colour)
returns_flow.png   : a made-up returns flow diagram (answers live in the arrows)
size_table.png     : a made-up T-shirt size table, drawn as a picture (centimetres)
All made up for this video, drawn by code: far cleaner than real scans or photos.
"""
from PIL import Image, ImageDraw, ImageFont

F = "/System/Library/Fonts/Helvetica.ttc"
def font(s, bold=False): return ImageFont.truetype(F, s, index=1 if bold else 0)
PAPER, INK = (250, 248, 242), (30, 32, 38)
Z = {1: (92, 170, 110), 2: (80, 130, 210), 3: (230, 150, 60)}   # zone colours


def zones():
    im = Image.new("RGB", (800, 560), PAPER); d = ImageDraw.Draw(im)
    d.text((30, 22), "International delivery zones", font=font(30, True), fill=INK)
    d.rectangle((30, 80, 770, 400), fill=(214, 228, 238))           # sea
    land = [("Canada", 2, (60, 100, 250, 170)), ("USA", 2, (70, 180, 240, 250)),
            ("Brazil", 3, (130, 280, 260, 380)), ("Ireland", 1, (288, 104, 392, 154)),
            ("France", 1, (330, 170, 440, 220)), ("Spain", 1, (310, 230, 420, 275)),
            ("Germany", 1, (450, 120, 560, 170)), ("Japan", 3, (640, 140, 740, 200)),
            ("Australia", 3, (580, 290, 740, 370))]
    for name, z, box in land:
        d.rounded_rectangle(box, 18, fill=Z[z], outline=INK, width=2)
        w = d.textlength(name, font=font(20, True))
        d.text(((box[0] + box[2] - w) / 2, (box[1] + box[3]) / 2 - 11), name, font=font(20, True), fill=INK)
    for i, (z, txt) in enumerate([(1, "7 working days, GBP 9.99"), (2, "10 working days, GBP 12.99"),
                                  (3, "14 working days, GBP 15.99")]):
        y = 425 + i * 42
        d.rectangle((40, y, 72, y + 28), fill=Z[z], outline=INK, width=2)
        d.text((88, y + 2), txt, font=font(22), fill=INK)
    im.save("delivery_zones.png", optimize=True)


def box(d, xy, text, diamond=False):
    x0, y0, x1, y1 = xy
    if diamond:
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        d.polygon([(cx, y0), (x1, cy), (cx, y1), (x0, cy)], fill=(255, 236, 200), outline=INK, width=2)
    else:
        d.rounded_rectangle(xy, 12, fill=(226, 236, 250), outline=INK, width=2)
    lines = text.split("\n")
    for i, l in enumerate(lines):
        w = d.textlength(l, font=font(19))
        d.text(((x0 + x1 - w) / 2, (y0 + y1) / 2 - 12 * len(lines) + 24 * i + 1), l, font=font(19), fill=INK)


def arrow(d, a, b, label=None, lab_at=None):
    d.line([a, b], fill=INK, width=3)
    (x0, y0), (x1, y1) = a, b
    if x0 == x1:
        s = 1 if y1 > y0 else -1
        d.polygon([(x1, y1), (x1 - 8, y1 - 14 * s), (x1 + 8, y1 - 14 * s)], fill=INK)
    else:
        s = 1 if x1 > x0 else -1
        d.polygon([(x1, y1), (x1 - 14 * s, y1 - 8), (x1 - 14 * s, y1 + 8)], fill=INK)
    if label:
        d.text(lab_at, label, font=font(18, True), fill=(160, 40, 40))


def flow():
    im = Image.new("RGB", (800, 620), PAPER); d = ImageDraw.Draw(im)
    d.text((30, 20), "Returning a book", font=font(30, True), fill=INK)
    box(d, (300, 70, 500, 120), "Book arrived")
    arrow(d, (400, 120), (400, 150))
    box(d, (290, 150, 510, 240), "Damaged?", diamond=True)
    arrow(d, (510, 195), (580, 195), "yes", (520, 168))
    box(d, (580, 165, 780, 225), "Photo, then\nreplacement")
    arrow(d, (400, 240), (400, 270), "no", (410, 242))
    box(d, (290, 270, 510, 360), "Was it a gift?", diamond=True)
    arrow(d, (510, 315), (580, 315), "yes", (520, 288))
    box(d, (580, 285, 780, 345), "Refund to a\ngift card")
    arrow(d, (400, 360), (400, 390), "no", (410, 362))
    box(d, (290, 390, 510, 480), "Opened?", diamond=True)
    arrow(d, (290, 435), (220, 435), "yes", (232, 408))
    box(d, (20, 405, 220, 465), "Store credit\nonly")
    arrow(d, (400, 480), (400, 520), "no", (410, 484))
    box(d, (300, 520, 500, 580), "Full refund")
    im.save("returns_flow.png", optimize=True)


def sizes():
    im = Image.new("RGB", (700, 400), PAPER); d = ImageDraw.Draw(im)
    d.text((30, 22), "Shop T-shirt sizes", font=font(30, True), fill=INK)
    rows = [("Size", "Chest (cm)", "Length (cm)"), ("S", "88-93", "69"), ("M", "98-103", "72"),
            ("L", "108-113", "75"), ("XL", "118-123", "78")]
    xs = [40, 220, 460]
    for i, r in enumerate(rows):
        y = 90 + i * 56
        if i == 0: d.rectangle((30, y - 8, 670, y + 40), fill=(226, 236, 250))
        d.line((30, y + 46, 670, y + 46), fill=(180, 180, 180), width=1)
        for x, c in zip(xs, r):
            d.text((x, y), c, font=font(26, i == 0), fill=INK)
    im.save("size_table.png", optimize=True)


if __name__ == "__main__":
    zones(); flow(); sizes()
    for f in ["delivery_zones.png", "returns_flow.png", "size_table.png"]:
        im = Image.open(f); import os
        print(f, im.size, os.path.getsize(f), "bytes")
