"""Draw a made-up bookshop receipt (448 x 672 pixels) with Pillow. No photo, no download."""
from PIL import Image, ImageDraw, ImageFont

W, H = 448, 672
INK, PAPER, RED = (34, 34, 40), (250, 248, 240), (200, 30, 40)
img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)
big = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 30)
txt = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 20)
small = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 14)

def centre(y, s, f):
    w = d.textlength(s, font=f)
    d.text(((W - w) / 2, y), s, fill=INK, font=f)

centre(40, "MADE-UP BOOKS", big)
centre(84, "Bookshop Helper demo receipt", small)
d.line([(32, 120), (W - 32, 120)], fill=INK, width=2)
rows = [("Order", "BK-1001"), ("Date", "2026-11-20"), ("", ""),
        ("The Quiet Garden", ""), ("  paperback x1", "9.99"),
        ("Delivery (UK)", "3.99"), ("", "")]
y = 140
for left, right in rows:
    d.text((32, y), left, fill=INK, font=txt)
    if right:
        w = d.textlength(right, font=txt)
        d.text((W - 32 - w, y), right, fill=INK, font=txt)
    y += 34
d.line([(32, y), (W - 32, y)], fill=INK, width=2)
y += 14
d.text((32, y), "TOTAL GBP", fill=INK, font=big)
w = d.textlength("13.98", font=big)
d.text((W - 32 - w, y), "13.98", fill=INK, font=big)
# red PAID stamp
d.rounded_rectangle([140, 470, 308, 540], radius=10, outline=RED, width=5)
w = d.textlength("PAID", font=big)
d.text(((W - w) / 2, 486), "PAID", fill=RED, font=big)
centre(600, "Thank you for reading!", small)
img.save("receipt.png", optimize=True)
print(img.size, img.mode)
