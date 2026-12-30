"""Draw ten Bookshop Helper order slips, easy to hard (See and Hear #4).

Every slip carries the same made-up order (BK-1006 from shared/orders.json),
so the only thing that changes is how hard it is to read. Drawn by code:
far cleaner than a real photo or scan. Writes slip01.png ... slip10.png and
truth.json (the exact text on each slip, in reading order).
"""
import json, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import numpy as np

MENLO = "/System/Library/Fonts/Menlo.ttc"
HAND = "/System/Library/Fonts/Supplemental/Bradley Hand Bold.ttf"
TOP = ["BOOKSHOP ORDER SLIP", "Order BK-1006", "Date 2026-12-02", "Customer C004"]
ROWS = [("Night Trains", "10.99"), ("Atlas of Rain", "18.00"), ("Subtotal", "28.99"),
        ("Postage", "9.99"), ("Total GBP", "38.98"), ("Paid by card", "38.98")]
END = ["Thank you for reading"]


def lines():
    return TOP + [f"{a} {b}" for a, b in ROWS] + END


def slip(size, font=MENLO, ink=0, paper=255, jitter=0, seed=4):
    f = ImageFont.truetype(font, size)
    w, lh, pad = int(size * 17), int(size * 1.5), int(size * 1.2)
    h = pad * 2 + lh * (len(TOP) + len(ROWS) + len(END) + 2)
    im = Image.new("L", (w, h), paper)
    d, r, y = ImageDraw.Draw(im), random.Random(seed), pad
    def put(x, text, anchor="la"):
        d.text((x + r.uniform(-jitter, jitter), y + r.uniform(-jitter, jitter)),
               text, fill=ink, font=f, anchor=anchor)
    for t in TOP:
        put(pad, t); y += lh
    y += lh
    for a, b in ROWS:
        put(pad, a); put(w - pad, b, "ra"); y += lh
    y += lh
    for t in END:
        put(pad, t); y += lh
    return im


def two_columns(size=24):
    f = ImageFont.truetype(MENLO, size)
    lh, pad, w = int(size * 1.5), int(size * 1.2), int(size * 34)
    h = pad * 2 + lh * 9
    im = Image.new("L", (w, h), 255)
    d = ImageDraw.Draw(im)
    left = TOP + ["Deliver to C004", "Thank you for reading"]
    for i, t in enumerate(left):
        d.text((pad, pad + i * lh), t, fill=0, font=f)
    x0, x1 = int(w * 0.55), w - pad
    for i, (a, b) in enumerate(ROWS):
        d.text((x0, pad + i * lh), a, fill=0, font=f)
        d.text((x1, pad + i * lh), b, fill=0, font=f, anchor="ra")
    text = left + [f"{a} {b}" for a, b in ROWS]   # left column first
    return im, text


def noise(im, sigma, seed=4):
    a = np.asarray(im, dtype=float)
    a += np.random.default_rng(seed).normal(0, sigma, a.shape)
    return Image.fromarray(np.clip(a, 0, 255).astype("uint8"))


def rotate(im, deg):
    return im.rotate(deg, resample=Image.BICUBIC, expand=True, fillcolor=255)


def shadow(im):  # uneven light: darker towards the right
    a = np.asarray(im, dtype=float)
    a *= np.linspace(1.0, 0.55, a.shape[1])[None, :]
    return Image.fromarray(a.astype("uint8"))


def main():
    clean = slip(26)
    photo = shadow(noise(rotate(slip(26), 2), 25).filter(ImageFilter.GaussianBlur(1.2)))
    cols, cols_text = two_columns()
    slips = [
        ("01", "clean", clean),
        ("02", "small font", slip(13)),
        ("03", "tiny font", slip(9)),
        ("04", "rotated 5°", rotate(clean, 5)),
        ("05", "low contrast", slip(26, ink=165, paper=200)),
        ("06", "noise", noise(clean, 70)),
        ("07", "blur", clean.filter(ImageFilter.GaussianBlur(2.5))),
        ("08", "photo-like", photo),
        ("09", "two columns", cols),
        ("10", "handwriting font", slip(30, font=HAND, jitter=3)),
    ]
    truth = {}
    for n, name, im in slips:
        path = f"slip{n}.png"
        if n == "08":                     # a phone photo is usually a JPEG
            path = f"slip{n}.jpg"
            im.save(path, quality=40)
        else:
            im.save(path, optimize=True)
        truth[path] = {"name": name, "px": list(im.size),
                       "text": cols_text if n == "09" else lines()}
    json.dump(truth, open("truth.json", "w"), indent=1, ensure_ascii=False)
    for p, t in truth.items():
        print(p, t["name"], "x".join(map(str, t["px"])))


if __name__ == "__main__":
    main()
