"""Draw tiny 28 x 28 grey icons with Pillow: a book, a letter B and a star.
Made by code, so far simpler and cleaner than real images."""
import math
import numpy as np
from PIL import Image, ImageDraw

SIZE = 28
NAMES = ["book", "B", "star"]   # class 0, 1, 2; class 3 = no label (null)


def draw(cls, rng):
    big = 112                           # draw 4x larger, then shrink (smooth edges)
    im = Image.new("L", (big, big), 0)
    d = ImageDraw.Draw(im)
    s = rng.uniform(0.8, 1.0)          # size jitter
    cx = big / 2 + rng.uniform(-8, 8)
    cy = big / 2 + rng.uniform(-8, 8)
    w = 3 + int(rng.integers(0, 3)) * 2 + 4
    if cls == 0:                        # closed book: cover, spine, page edge
        hw, hh = 32 * s, 42 * s
        w = max(5, w - 3)
        d.rectangle([cx - hw, cy - hh, cx + hw, cy + hh], outline=255, width=w)
        d.line([cx - hw + 14 * s, cy - hh, cx - hw + 14 * s, cy + hh], fill=255, width=w)
        d.line([cx - hw + 26 * s, cy - hh * 0.4, cx + hw - 10 * s, cy - hh * 0.4], fill=255, width=w)
    elif cls == 1:                      # letter B
        hh = 40 * s
        x0 = cx - 22 * s
        d.line([x0, cy - hh, x0, cy + hh], fill=255, width=w + 2)
        d.arc([x0 - 26 * s, cy - hh, x0 + 40 * s, cy], -90, 90, fill=255, width=w + 2)
        d.arc([x0 - 34 * s, cy, x0 + 48 * s, cy + hh], -90, 90, fill=255, width=w + 2)
        d.line([x0, cy - hh, x0 + 8 * s, cy - hh], fill=255, width=w + 2)
        d.line([x0, cy + hh, x0 + 8 * s, cy + hh], fill=255, width=w + 2)
    else:                               # five-pointed star outline
        r1, r2 = 44 * s, 18 * s
        a0 = rng.uniform(-0.2, 0.2) - math.pi / 2
        pts = [(cx + (r1 if i % 2 == 0 else r2) * math.cos(a0 + i * math.pi / 5),
                cy + (r1 if i % 2 == 0 else r2) * math.sin(a0 + i * math.pi / 5)) for i in range(10)]
        d.polygon(pts, outline=255, width=w)
    return np.array(im.resize((SIZE, SIZE), Image.LANCZOS), dtype=np.uint8)


def dataset(n_per=1000, seed=0):
    rng = np.random.default_rng(seed)
    X, y = [], []
    for cls in range(3):
        for _ in range(n_per):
            X.append(draw(cls, rng)); y.append(cls)
    return np.stack(X), np.array(y)
