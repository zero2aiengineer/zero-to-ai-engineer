"""Draw 30 Bookshop Helper receipts with known answers, easy to hard (See and Hear #12).

One receipt per order in orders_ep12.json. Each has five labelled fields:
merchant, date, order id, line items and total. Printed styles vary
(date formats, "£" / "GBP", capitals) the way real receipts do. Drawn by
code with Pillow: far cleaner than real photos and scans.
Writes receipts/r01.png ... r30.png (JPEG for the photo-like ones) and truth.json.
"""
import json, random, sys
from datetime import date
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import numpy as np

MENLO = "/System/Library/Fonts/Menlo.ttc"
SHOPS = ["Made-Up Books, Leeds", "Made-Up Books, York", "Made-Up Books, Bath", "Made-Up Books Online"]


def fmt_date(iso, k):
    d = date.fromisoformat(iso)
    return [d.isoformat(), d.strftime("%d/%m/%Y"), d.strftime("%d %b %Y"), d.strftime("%b %d, %Y")][k % 4]


def fmt_gbp(x, k):
    return [f"£{x:.2f}", f"GBP {x:.2f}", f"{x:.2f}"][k % 3]


def truth_of(o, i):
    items = [{"title": it["title"], "qty": it["qty"], "line_gbp": round(it["qty"] * it["price_gbp"], 2)}
             for it in o["items"]]
    post = round(o["total_gbp"] - sum(x["line_gbp"] for x in items), 2) + 0.0   # no "-0.00"
    return {"merchant": SHOPS[i % 4], "date": o["placed"], "order_id": o["id"],
            "items": items, "postage_gbp": post, "total_gbp": o["total_gbp"]}


def draw(t, i, size, ink=0, paper=255):
    f = ImageFont.truetype(MENLO, size)
    head = [t["merchant"].upper() if i % 2 else t["merchant"], "Receipt",
            "Date: " + fmt_date(t["date"], i), "Order: " + t["order_id"]]
    rows = [(f'{x["qty"]} x {x["title"]}', f'{x["line_gbp"]:.2f}') for x in t["items"]]
    rows += [("Postage", f'{t["postage_gbp"]:.2f}'), ("TOTAL", fmt_gbp(t["total_gbp"], i))]
    lh, pad = int(size * 1.5), int(size * 1.2)
    w = int(size * 0.62 * 40) + 2 * pad
    h = 2 * pad + lh * (len(head) + len(rows) + 3)
    im = Image.new("L", (w, h), paper)
    d, y = ImageDraw.Draw(im), pad
    for s in head:
        d.text((pad, y), s, fill=ink, font=f); y += lh
    y += lh
    for a, b in rows:
        d.text((pad, y), a, fill=ink, font=f); d.text((w - pad, y), b, fill=ink, font=f, anchor="ra"); y += lh
    y += lh
    d.text((pad, y), "Thank you", fill=ink, font=f)
    return im


def noise(im, sigma, seed):
    a = np.asarray(im, dtype=float) + np.random.default_rng(seed).normal(0, sigma, im.size[::-1])
    return Image.fromarray(np.clip(a, 0, 255).astype("uint8"))


def rotate(im, deg):
    return im.rotate(deg, resample=Image.BICUBIC, expand=True, fillcolor=255)


def shadow(im):
    a = np.asarray(im, dtype=float) * np.linspace(1.0, 0.6, im.size[0])[None, :]
    return Image.fromarray(a.astype("uint8"))


MEDIUM = [("small font", lambda t, i: draw(t, i, 13)),
          ("rotated 2°", lambda t, i: rotate(draw(t, i, 20), 2)),
          ("low contrast", lambda t, i: draw(t, i, 20, ink=120, paper=215)),
          ("JPEG q30", lambda t, i: draw(t, i, 16)),
          ("soft blur", lambda t, i: draw(t, i, 18).filter(ImageFilter.GaussianBlur(0.9)))]
HARD = [("noise", lambda t, i: noise(draw(t, i, 20), 60, i)),
        ("blur", lambda t, i: draw(t, i, 20).filter(ImageFilter.GaussianBlur(1.8))),
        ("rotated 5°", lambda t, i: rotate(draw(t, i, 20), 5)),
        ("tiny font", lambda t, i: draw(t, i, 10)),
        ("photo-like", lambda t, i: shadow(noise(rotate(draw(t, i, 18), 2), 25, i)
                                           .filter(ImageFilter.GaussianBlur(1.1))))]


def main():
    orders = json.load(open(sys.argv[1]))
    truth = {}
    for i, o in enumerate(orders):
        t = truth_of(o, i)
        if i < 10:
            level, kind, im = "easy", "clean", draw(t, i, 22)
        else:
            level, table = ("medium", MEDIUM) if i < 20 else ("hard", HARD)
            kind, make = table[i % 5]
            im = make(t, i)
        name = f"r{i + 1:02d}." + ("jpg" if kind in ("JPEG q30", "photo-like") else "png")
        if name.endswith("jpg"):
            im.save("receipts/" + name, quality=30 if kind == "JPEG q30" else 45)
        else:
            im.save("receipts/" + name, optimize=True)
        truth[name] = dict(t, level=level, kind=kind, px=list(im.size))
    json.dump(truth, open("truth.json", "w"), indent=1, ensure_ascii=False)
    for n, t in truth.items():
        print(n, t["level"], t["kind"], "x".join(map(str, t["px"])), t["order_id"], t["total_gbp"])


if __name__ == "__main__":
    main()
