"""Made-up data for See and Hear #3. Supplier, invoice and shop sales are invented.
Invoice prices are GBP (the made-up shop is in the UK)."""
SUPPLIER = "Quillmoor Book Supplies"
INVOICE_NO = "QBS-10473"
DATE = "2026-12-18"
# (title, quantity, unit price in GBP)
LINES = [
    ("The Quiet Garden", 12, "5.40"), ("Maps of the Sea", 6, "12.10"),
    ("Bread Every Day", 10, "6.85"), ("Small Engines", 8, "4.95"),
    ("Night Trains", 10, "5.20"), ("The Salt Road", 5, "9.75"),
    ("Kite Weather", 12, "3.60"), ("Owl at the Window", 15, "2.95"),
    ("Paper Boats", 8, "4.40"), ("A Year of Soups", 6, "8.30"),
    ("Moss and Stone", 4, "11.20"), ("The Long Field", 10, "5.65"),
    ("Counting Stars", 12, "3.15"), ("Winter Lanterns", 9, "4.70"),
]
PAGE1 = 8   # lines on page 1; the rest go on page 2
# made-up weekly sales, number of books sold (5 weeks to 21 Dec 2026)
WEEKS = ["23 Nov", "30 Nov", "7 Dec", "14 Dec", "21 Dec"]
SALES = {"Fiction": [38, 42, 51, 64, 77], "Children": [29, 31, 40, 47, 58],
         "Cookery": [12, 15, 14, 19, 26]}
