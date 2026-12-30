"""Draw 20 Bookshop Helper receipts, easy to hard (See and Hear #14).

Each receipt is for an order in shared/orders.json, except two made-up
problem receipts (an order we never had, and a printed total that does not
match our order). Drawn by code with Pillow: far cleaner than real photos
and scans. Writes receipts/rNN.png|jpg, truth.json (exact text and fields)
and hashes.json (sha256 of each file, so the local stub can recognise it).
"""
import hashlib, json, os, random, sys
from decimal import Decimal
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import numpy as np

SHARED = os.environ["SHARED"]
ORDERS = {o["id"]: o for o in json.load(open(os.path.join(SHARED, "orders.json")))}
MENLO = "/System/Library/Fonts/Menlo.ttc"
HAND = "/System/Library/Fonts/Supplemental/Bradley Hand Bold.ttf"
COURIER = "/System/Library/Fonts/Supplemental/Courier New.ttf"


def fields(oid, total=None, postage=None, date=None):
    if oid in ORDERS:
        o = ORDERS[oid]
        items = [(it["title"] + (f" x{it['qty']}" if it["qty"] > 1 else ""),
                  Decimal(str(it["price_gbp"])) * it["qty"]) for it in o["items"]]
        date = date or o["placed"]
        tot = Decimal(str(o["total_gbp"]))
    else:   # made up: an order id the shop never had
        items, date, tot = [("Winter Lanterns", Decimal("14.50"))], date, Decimal("18.49")
    sub = sum((p for _, p in items), Decimal("0"))
    post = tot - sub if postage is None else Decimal(postage)
    tot = sub + post if total is None else Decimal(total)
    return {"order_id": oid, "date": date, "items": [[t, f"{p:.2f}"] for t, p in items],
            "subtotal": f"{sub:.2f}", "postage": f"{post:.2f}", "total": f"{tot:.2f}"}


def lines(f):
    top = ["MADE-UP BOOKS", "RECEIPT", f"Order {f['order_id']}", f"Date {f['date']}"]
    rows = [(t, p) for t, p in f["items"]] + [("Subtotal", f["subtotal"]), ("Postage", f["postage"]),
            ("Total GBP", f["total"]), ("Paid by card", f["total"])]
    return top, rows


def draw(f, size=24, font=MENLO, ink=0, paper=255, jitter=0, seed=14):
    top, rows = lines(f)
    ft = ImageFont.truetype(font, size)
    w, lh, pad = int(size * 21), int(size * 1.5), int(size * 1.2)
    h = pad * 2 + lh * (len(top) + len(rows) + 3)
    im = Image.new("L", (w, h), paper)
    d, r, y = ImageDraw.Draw(im), random.Random(seed), pad
    def put(x, text, anchor="la"):
        d.text((x + r.uniform(-jitter, jitter), y + r.uniform(-jitter, jitter)),
               text, fill=ink, font=ft, anchor=anchor)
    for t in top:
        put(pad, t); y += lh
    y += lh
    for a, b in rows:
        put(pad, a); put(w - pad, b, "ra"); y += lh
    y += lh
    put(pad, "Thank you for reading")
    text = top + [f"{a} {b}" for a, b in rows] + ["Thank you for reading"]
    return im, text


def noise(im, sigma, seed=14):
    a = np.asarray(im, dtype=float) + np.random.default_rng(seed).normal(0, sigma, im.size[::-1])
    return Image.fromarray(np.clip(a, 0, 255).astype("uint8"))


def rotate(im, deg):
    return im.rotate(deg, resample=Image.BICUBIC, expand=True, fillcolor=255)


def shadow(im, low=0.55):    # uneven light: darker towards the right
    a = np.asarray(im, dtype=float) * np.linspace(1.0, low, im.size[0])[None, :]
    return Image.fromarray(a.astype("uint8"))


def fade(im, seed=14):       # thermal paper fading: ink lighter in patches, top to bottom
    a = np.asarray(im, dtype=float)
    g = np.linspace(0, 1, a.shape[0])[:, None] * 120 + 60
    a = np.where(a < 128, np.minimum(255, a + g), a)
    return noise(Image.fromarray(a.astype("uint8")), 12, seed)


def crease(im):              # a fold: dark band across the middle, a little blur
    a = np.asarray(im, dtype=float)
    y = np.arange(a.shape[0])[:, None]
    a *= 1 - 0.45 * np.exp(-((y - a.shape[0] * 0.55) / 9.0) ** 2)
    return Image.fromarray(a.astype("uint8")).filter(ImageFilter.GaussianBlur(0.8))


def main(out="receipts"):
    os.makedirs(out, exist_ok=True)
    plan = [  # (name, order, how hard)
        ("clean", "BK-1001"), ("clean", "BK-1002"), ("clean", "BK-1003"), ("clean", "BK-1004"),
        ("clean", "BK-1005"), ("clean", "BK-1006"), ("clean", "BK-1007"),
        ("small font", "BK-1001"), ("tiny font", "BK-1006"), ("rotated 4°", "BK-1003"),
        ("low contrast", "BK-1004"), ("noise", "BK-1005"), ("blur", "BK-1006"),
        ("photo-like", "BK-1002"), ("handwriting", "BK-1007"), ("faded", "BK-1001"),
        ("fold + noise", "BK-1003"), ("photo, 8° tilt", "BK-1006"),
        ("unknown order", "BK-1042"), ("wrong total", "BK-1005")]
    truth, hashes = {}, {}
    for i, (name, oid) in enumerate(plan, 1):
        f = fields(oid, date="2026-12-19") if oid == "BK-1042" else (
            fields(oid, postage="3.90") if name == "wrong total" else fields(oid))
        im, text = draw(f)
        if name == "small font": im, text = draw(f, size=12)
        elif name == "tiny font": im, text = draw(f, size=8)
        elif name == "rotated 4°": im = rotate(im, 4)
        elif name == "low contrast": im, text = draw(f, ink=170, paper=205)
        elif name == "noise": im = noise(im, 75)
        elif name == "blur": im = im.filter(ImageFilter.GaussianBlur(2.4))
        elif name == "photo-like": im = shadow(noise(rotate(im, 2), 25).filter(ImageFilter.GaussianBlur(1.2)))
        elif name == "handwriting": im, text = draw(f, size=28, font=HAND, jitter=3)
        elif name == "faded": im, text = draw(f, font=COURIER); im = fade(im)
        elif name == "fold + noise": im = noise(crease(im), 40)
        elif name == "photo, 8° tilt": im = shadow(noise(rotate(im, 8), 30).filter(ImageFilter.GaussianBlur(1.4)), 0.5)
        jpeg = name.startswith("photo")
        path = f"{out}/r{i:02d}." + ("jpg" if jpeg else "png")
        im.save(path, quality=45) if jpeg else im.save(path, optimize=True)
        truth[path] = {"name": name, "px": list(im.size), "text": text, "fields": f}
        hashes[hashlib.sha256(open(path, "rb").read()).hexdigest()] = path
    json.dump(truth, open("truth.json", "w"), indent=1, ensure_ascii=False)
    json.dump(hashes, open("hashes.json", "w"), indent=1)
    for p, t in truth.items():
        print(p, f"{t['name']:<15}", "x".join(map(str, t["px"])), os.path.getsize(p), "bytes")


if __name__ == "__main__":
    main(*sys.argv[1:])
