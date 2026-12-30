"""Media for See and Hear #13, all made with code (no downloads).
- photo.jpg: a drawn 'damaged book' phone photo, 4032 x 3024 px (12 MP)
- invoice4.pdf: a made-up 4-page supplier invoice (2 invoice pages, 2 terms pages)
- note1..3.wav: three customer voice notes from macOS say, 16 kHz mono
Drawn media is far cleaner than a real photo, scan or recording."""
import subprocess, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
from fpdf import FPDF

# 1. photo: a book on a table with a torn corner and a water stain
W, H = 4032, 3024
im = Image.new("RGB", (W, H), (186, 150, 112))            # wooden table
d = ImageDraw.Draw(im)
for y in range(0, H, 96):
    d.line([0, y, W, y + 40], fill=(170, 136, 100), width=10)   # wood grain
d.rectangle([1100, 500, 2950, 2600], fill=(40, 70, 120))      # book cover
d.polygon([(2650, 500), (2950, 500), (2950, 820)], fill=(186, 150, 112))  # torn corner
d.ellipse([1300, 1700, 2100, 2350], fill=(70, 95, 135))       # water stain
f = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 170)
d.text((1250, 800), "The Quiet", font=f, fill=(240, 230, 200))
d.text((1250, 1000), "Garden", font=f, fill=(240, 230, 200))
im.save("photo.jpg", quality=80)

# 2. a 4-page invoice: pages 1-2 lines, pages 3-4 standard terms
pdf = FPDF()
pdf.set_font("Helvetica", size=12)
for p in range(1, 5):
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, f"Made-up Book Supplies - Invoice MBS-2207 - page {p} of 4", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", size=12)
    if p <= 2:
        for i in range(1, 21):
            pdf.cell(0, 8, f"Line {i + 20 * (p - 1)}: book title {i}   qty 2   GBP 7.49", new_x="LMARGIN", new_y="NEXT")
    else:
        for i in range(1, 21):
            pdf.cell(0, 8, f"Term {i + 20 * (p - 3)}: standard terms and conditions text.", new_x="LMARGIN", new_y="NEXT")
pdf.output("invoice4.pdf")

# 3. voice notes (made-up customers)
from notes import NOTES
for i, text in enumerate(NOTES, 1):
    subprocess.run(["say", "-v", "Daniel", "-o", f"note{i}.aiff", text], check=True)
    subprocess.run(["afconvert", "-f", "WAVE", "-d", "LEI16@16000", "-c", "1", f"note{i}.aiff", f"note{i}.wav"], check=True)
print("ok")
