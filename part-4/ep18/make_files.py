"""Make the two local test inputs: a receipt image (Pillow) and a
one-page pantry PDF (fpdf2). Both are drawn here; nothing is downloaded."""
from PIL import Image, ImageDraw, ImageFont
from fpdf import FPDF

LINES = ["PANTRY SHOP", "", "eggs 12   USD 3.20", "milk 2    USD 1.10",
         "rice 1    USD 4.50", "", "TOTAL     USD 8.80"]

img = Image.new("RGB", (600, 800), "white")
d = ImageDraw.Draw(img)
font = ImageFont.load_default(size=40)
for i, line in enumerate(LINES):
    d.text((60, 80 + i * 80), line, fill="black", font=font)
img.save("receipt.png")

# a big "phone photo" of the same receipt, for the shrink scene
img.resize((1500, 2000)).save("photo.png")

pdf = FPDF(format="A4")
pdf.add_page()
pdf.set_font("Helvetica", size=20)
pdf.cell(0, 14, "Pantry list", new_x="LMARGIN", new_y="NEXT")
pdf.set_font("Helvetica", size=14)
for line in ["eggs 12 USD 3.20", "milk 2 USD 1.10", "rice 1 USD 4.50"]:
    pdf.cell(0, 10, line, new_x="LMARGIN", new_y="NEXT")
pdf.output("pantry.pdf")
print("made receipt.png, photo.png, pantry.pdf")
