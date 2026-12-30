"""Draw toy Bookshop Helper pictures with Pillow and write a caption for each from its drawing parameters.

Books: cover colour, sticker shape, sticker count, intact or torn corner, tiny title.
Receipts and order slips: paper only. Every picture is 96 x 96 pixels.
"""
import random
from PIL import Image, ImageDraw, ImageFont

SIZE = 96
COLOURS = {"red": (200, 40, 45), "blue": (40, 80, 190), "green": (35, 140, 70), "yellow": (225, 185, 40)}
SHAPES = ["circle", "triangle"]
COUNTS = {1: "one", 2: "two", 3: "three", 4: "four"}
TITLES = ["BIRDS", "BOATS"]
def font(px):
    return ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", px)


def jitter(rng, rgb, d=18):
    return tuple(max(0, min(255, c + rng.randint(-d, d))) for c in rgb)


def table(rng):
    g = rng.randint(70, 110)
    return (g, g - 5, g - 15)


def draw_book(rng, colour, shape, count, torn, title, title_px=7):
    bg = table(rng)
    im = Image.new("RGB", (SIZE, SIZE), bg)
    d = ImageDraw.Draw(im)
    w, h = rng.randint(54, 62), rng.randint(70, 80)
    x0, y0 = rng.randint(6, SIZE - w - 6), rng.randint(4, SIZE - h - 4)
    c = jitter(rng, COLOURS[colour])
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=c)
    d.rectangle([x0, y0, x0 + 6, y0 + h], fill=tuple(int(v * 0.6) for v in c))  # spine
    d.text((x0 + 9, y0 + 3), title, font=font(title_px), fill=(245, 245, 240))
    r = 5
    for i in range(count):  # stickers in a row
        cx, cy = x0 + 16 + i * 11, y0 + h // 2 + rng.randint(-3, 3)
        if shape == "circle":
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(250, 250, 250))
        else:
            d.polygon([(cx, cy - r), (cx - r, cy + r), (cx + r, cy + r)], fill=(250, 250, 250))
    if torn:  # jagged corner cut away, top right
        k = rng.randint(20, 26)
        pts = [(x0 + w - k, y0 - 1), (x0 + w + 1, y0 - 1), (x0 + w + 1, y0 + k)]
        for s in range(1, 5):  # jagged tear back along the diagonal
            t = s / 5
            off = rng.randint(-3, 3)
            pts.append((x0 + w - k * t + off, y0 + k - k * t + off))
        d.polygon(pts, fill=bg)
    return im


def draw_receipt(rng):
    im = Image.new("RGB", (SIZE, SIZE), table(rng))
    d = ImageDraw.Draw(im)
    w = rng.randint(34, 42)
    x0, y0 = rng.randint(10, SIZE - w - 10), rng.randint(2, 8)
    d.rectangle([x0, y0, x0 + w, SIZE - rng.randint(2, 8)], fill=(248, 247, 240))
    for i in range(rng.randint(6, 9)):
        y = y0 + 8 + i * 8
        d.line([x0 + 4, y, x0 + rng.randint(w // 2, w - 4), y], fill=(90, 90, 95), width=2)
    return im


def draw_slip(rng):
    im = Image.new("RGB", (SIZE, SIZE), table(rng))
    d = ImageDraw.Draw(im)
    h = rng.randint(44, 54)
    x0, y0 = rng.randint(2, 8), rng.randint(10, SIZE - h - 10)
    d.rectangle([x0, y0, SIZE - rng.randint(2, 8), y0 + h], fill=(250, 238, 200))
    x = x0 + 8
    while x < x0 + 50:  # barcode
        bw = rng.choice([1, 2, 3])
        d.rectangle([x, y0 + h - 20, x + bw - 1, y0 + h - 6], fill=(30, 30, 30))
        x += bw + rng.choice([1, 2])
    d.rectangle([x0 + 6, y0 + 6, x0 + 40, y0 + 18], outline=(60, 60, 60), width=2)
    return im


def caption(rng, a):
    """Captions vary in detail, like real ones: each part is left out some of the time."""
    if a["kind"] == "receipt":
        return rng.choice(["a receipt", "a shop receipt", "a shop receipt with printed lines"])
    if a["kind"] == "slip":
        return rng.choice(["an order slip", "an order slip with a barcode"])
    head = "a " + a["colour"] + " book" if rng.random() < 0.85 else "a book"
    if rng.random() < 0.7:
        head += " with a torn corner" if a["torn"] else " in good condition"
    rest = []
    if rng.random() < 0.7:
        n = a["count"]
        rest.append(f'{COUNTS[n]} {a["shape"]}{"s" if n > 1 else ""}')
    if rng.random() < 0.5:
        rest.append("titled " + a["title"])
    return ", ".join([head] + rest)


def make(n_books, n_paper, seed, counts=(1, 2, 3), title_px=7, titles=TITLES):
    """Return a list of (image, caption, attributes)."""
    rng = random.Random(seed)
    out = []
    for _ in range(n_books):
        a = dict(kind="book", colour=rng.choice(list(COLOURS)), shape=rng.choice(SHAPES),
                 count=rng.choice(counts), torn=rng.random() < 0.5, title=rng.choice(titles))
        im = draw_book(rng, a["colour"], a["shape"], a["count"], a["torn"], a["title"], title_px)
        out.append((im, caption(rng, a), a))
    for _ in range(n_paper):
        for kind, f in (("receipt", draw_receipt), ("slip", draw_slip)):
            a = dict(kind=kind)
            im = f(rng)
            out.append((im, caption(rng, a), a))
    rng.shuffle(out)
    return out


if __name__ == "__main__":
    train = make(240, 30, seed=10)
    print(len(train))
    sheet = Image.new("RGB", (96 * 8, 96), "white")
    for i, (im, cap, a) in enumerate(train[:8]):
        sheet.paste(im, (96 * i, 0))
        print(i, cap)
    sheet.save("peek.png")
