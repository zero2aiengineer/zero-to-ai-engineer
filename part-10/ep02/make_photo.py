"""Draw a photo-like picture of a damaged book with order slip BK-1005.

Everything is drawn with Pillow: no photo from the internet. It is cleaner
than a real phone photo. Size 4032 x 3024 px, like a 12-megapixel phone
camera. Also makes a small, tilted, blurred copy (a poor photo).
"""
import random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

random.seed(7)
W, H = 4032, 3024
FONT = "/System/Library/Fonts/Courier.ttc"
SANS = "/System/Library/Fonts/Helvetica.ttc"


def font(path, size):
    return ImageFont.truetype(path, size)


# wooden table: warm gradient with grain lines
img = Image.new("RGB", (W, H))
d = ImageDraw.Draw(img)
for y in range(H):
    k = y / H
    d.line([(0, y), (W, y)], fill=(int(150 - 40 * k), int(105 - 30 * k), int(70 - 20 * k)))
for _ in range(260):
    y = random.randint(0, H)
    c = random.randint(-18, 12)
    d.line([(0, y), (W, y + random.randint(-40, 40))],
           fill=(120 + c, 82 + c, 52 + c), width=random.randint(2, 6))

# the book: hardback cover, seen from above, slightly turned
book = Image.new("RGBA", (1700, 2300), (0, 0, 0, 0))
b = ImageDraw.Draw(book)
b.rounded_rectangle([0, 0, 1700, 2300], 30, fill=(32, 74, 110))
b.rectangle([0, 0, 120, 2300], fill=(24, 56, 86))             # spine edge
b.text((300, 380), "Small", font=font(SANS, 230), fill=(236, 226, 196))
b.text((300, 640), "Engines", font=font(SANS, 230), fill=(236, 226, 196))
b.ellipse([520, 1150, 1180, 1810], outline=(236, 226, 196), width=26)  # cog
for i in range(8):
    import math
    a = i * math.pi / 4
    cx, cy = 850 + 380 * math.cos(a), 1480 + 380 * math.sin(a)
    b.ellipse([cx - 60, cy - 60, cx + 60, cy + 60], fill=(236, 226, 196))
# damage: a torn, crushed top-right corner and a long tear
b.polygon([(1250, 0), (1700, 0), (1700, 520)], fill=(0, 0, 0, 0))
b.polygon([(1250, 0), (1700, 520), (1420, 300)], fill=(210, 196, 160))
b.line([(1700, 900), (1300, 1050), (1120, 1010), (900, 1150)], fill=(210, 196, 160), width=22)
b.line([(1700, 905), (1300, 1056), (1120, 1016), (900, 1156)], fill=(70, 60, 50), width=6)
book = book.rotate(8, expand=True, resample=Image.BICUBIC)
shadow = Image.new("RGBA", book.size, (0, 0, 0, 0))
shadow.paste((0, 0, 0, 120), mask=book.split()[3])
shadow = shadow.filter(ImageFilter.GaussianBlur(40))
img.paste(shadow, (460, 420), shadow)
img.paste(book, (380, 330), book)

# the order slip: white paper, slightly turned, typed text
slip = Image.new("RGBA", (1300, 1500), (246, 244, 236, 255))
s = ImageDraw.Draw(slip)
s.text((80, 70), "Bookshop", font=font(SANS, 110), fill=(30, 30, 30))
s.text((80, 200), "Order slip", font=font(SANS, 70), fill=(80, 80, 80))
s.line([(80, 310), (1220, 310)], fill=(60, 60, 60), width=4)
rows = [("Order", "BK-1005"), ("Customer", "C003"),
        ("Item", "Small Engines"), ("Type", "hardback"), ("Qty", "1")]
for i, (k, v) in enumerate(rows):
    s.text((80, 380 + i * 170), k, font=font(FONT, 72), fill=(70, 70, 70))
    s.text((520, 380 + i * 170), v, font=font(FONT, 80 if k == "Order" else 72), fill=(20, 20, 20))
s.text((80, 1300), "Thank you!", font=font(SANS, 70), fill=(80, 80, 80))
slip = slip.rotate(-6, expand=True, resample=Image.BICUBIC)
sh2 = Image.new("RGBA", slip.size, (0, 0, 0, 0))
sh2.paste((0, 0, 0, 110), mask=slip.split()[3])
sh2 = sh2.filter(ImageFilter.GaussianBlur(30))
img.paste(sh2, (2520, 980), sh2)
img.paste(slip, (2450, 900), slip)

# lighting fall-off and sensor noise, so it looks a little like a photo
vign = Image.radial_gradient("L").resize((W, H)).point(lambda v: int(v * 0.55))
img = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), img, vign)
noise = Image.effect_noise((W, H), 22).convert("RGB")
img = Image.blend(img, noise, 0.06)
img.save("photo.jpg", quality=92)
img.save("photo.png")

# a poor photo: small, tilted and blurred (made on purpose)
poor = img.rotate(14, resample=Image.BICUBIC, fillcolor=(90, 60, 40))
poor = poor.resize((360, 270), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.2))
poor.save("poor.jpg", quality=60)

for f in ["photo.jpg", "photo.png", "poor.jpg"]:
    im = Image.open(f)
    import os
    print(f, im.size, im.format, os.path.getsize(f), "bytes")
