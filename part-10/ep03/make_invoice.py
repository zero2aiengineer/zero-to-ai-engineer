"""Draw the made-up 2-page supplier invoice as a real PDF with a text layer (fpdf2)."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent))
from decimal import Decimal
from fpdf import FPDF
from data import SUPPLIER, INVOICE_NO, DATE, LINES, PAGE1

def amount(q, p): return (Decimal(p) * q).quantize(Decimal("0.01"))
TOTAL = sum(amount(q, p) for _, q, p in LINES)

import datetime
pdf = FPDF(format="A4"); pdf.set_creation_date(datetime.datetime(2026, 12, 18, tzinfo=datetime.timezone.utc))
pdf.set_auto_page_break(False)
def head(page):
    pdf.add_page(); pdf.set_font("Helvetica", "B", 18)
    pdf.cell(0, 10, SUPPLIER, new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 6, f"Invoice {INVOICE_NO}   Date {DATE}   Page {page} of 2", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, "Bill to: Bookshop Helper shop (made-up)   Currency: GBP", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4); pdf.set_font("Helvetica", "B", 11)
    for w, t in ((95, "Item"), (20, "Qty"), (35, "Unit"), (35, "Amount")):
        pdf.cell(w, 8, t, border="B", align="L" if t == "Item" else "R")
    pdf.ln(); pdf.set_font("Helvetica", "", 11)
def row(t, q, p):
    pdf.cell(95, 8, t); pdf.cell(20, 8, str(q), align="R")
    pdf.cell(35, 8, p, align="R"); pdf.cell(35, 8, str(amount(q, p)), align="R"); pdf.ln()
head(1)
for l in LINES[:PAGE1]: row(*l)
pdf.cell(0, 8, "Continued on page 2", align="R")
head(2)
for l in LINES[PAGE1:]: row(*l)
pdf.ln(2); pdf.set_font("Helvetica", "B", 12)
pdf.cell(150, 9, "Total due (GBP)", align="R"); pdf.cell(35, 9, str(TOTAL), align="R")
pdf.output("invoice.pdf")
print("invoice.pdf", len(LINES), "lines, total", TOTAL)
