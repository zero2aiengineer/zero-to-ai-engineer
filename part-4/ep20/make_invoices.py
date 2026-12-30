"""Make four made-up supplier invoices (three text files, one PDF drawn
with fpdf2) and truth.json, the hand-checked answers. Nothing is
downloaded; every supplier and number is invented."""
import json
from fpdf import FPDF

TEXTS = {
"green-farm.txt": """GREEN FARM EGGS
Invoice INV-1041
Date: 2026-11-03

Eggs, tray of 30   4 x 9.60   38.40
Delivery           1 x 5.00    5.00

Total: USD 43.40
""",
"hill-dairy.txt": """Hill Dairy Ltd | Bill no. HD-208 | 05/11/2026
Milk 1 L ...... 24 @ 1.10 = 26.40
Butter 250 g ..  6 @ 2.35 = 14.10
Amount due (USD) 40.50
""",
"bean-barn.txt": """From: Bean Barn
Ref BB-5512, issued 10 Nov 2026
- 2 x coffee beans 1 kg, USD 18.50 each: 37.00
- 3 x tea, 100 bags, USD 4.20 each: 12.60
Please pay USD 49.60
""",
}
for name, text in TEXTS.items():
    with open(name, "w") as f:
        f.write(text)

pdf = FPDF(format="A4")
pdf.add_page()
pdf.set_font("Helvetica", size=20)
pdf.cell(0, 14, "Rice & Co", new_x="LMARGIN", new_y="NEXT")
pdf.set_font("Helvetica", size=12)
for line in ["Invoice RC-77    7 November 2026", "",
             "Item          Qty   Unit (USD)   Amount (USD)",
             "Rice 5 kg       3        11.25          33.75",
             "Flour 2 kg      4         3.80          15.20", "",
             "Total (USD)                             48.95"]:
    pdf.cell(0, 8, line, new_x="LMARGIN", new_y="NEXT")
pdf.output("rice-co.pdf")


def line(item, qty, unit, amount):
    return {"item": item, "qty": qty, "unit": unit, "amount": amount}


TRUTH = {
 "green-farm.txt": {"supplier": "Green Farm Eggs", "number": "INV-1041",
   "date": "2026-11-03", "currency": "USD", "total": 43.4,
   "lines": [line("Eggs, tray of 30", 4, 9.6, 38.4), line("Delivery", 1, 5.0, 5.0)]},
 "hill-dairy.txt": {"supplier": "Hill Dairy Ltd", "number": "HD-208",
   "date": "2026-11-05", "currency": "USD", "total": 40.5,
   "lines": [line("Milk 1 L", 24, 1.1, 26.4), line("Butter 250 g", 6, 2.35, 14.1)]},
 "bean-barn.txt": {"supplier": "Bean Barn", "number": "BB-5512",
   "date": "2026-11-10", "currency": "USD", "total": 49.6,
   "lines": [line("Coffee beans 1 kg", 2, 18.5, 37.0), line("Tea, 100 bags", 3, 4.2, 12.6)]},
 "rice-co.pdf": {"supplier": "Rice & Co", "number": "RC-77",
   "date": "2026-11-07", "currency": "USD", "total": 48.95,
   "lines": [line("Rice 5 kg", 3, 11.25, 33.75), line("Flour 2 kg", 4, 3.8, 15.2)]},
}
with open("truth.json", "w") as f:
    json.dump(TRUTH, f, indent=1)
print("made 3 .txt invoices, rice-co.pdf and truth.json")
