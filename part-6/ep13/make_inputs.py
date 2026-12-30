"""Make the two made-up inputs for RAG #13 (run once, locally).

delivery-prices.pdf: a one-page price sheet whose generator draws the
table column by column (as some PDF tools do), with a running header
and footer. track-order.html: a help page wrapped in site clutter.
All facts are made up and match the shared help pages. Prices are GBP."""
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

c = canvas.Canvas("delivery-prices.pdf", pagesize=A4, invariant=1)
c.setTitle("Delivery prices")
W, H = A4
c.setFont("Helvetica", 9)
c.drawString(56, H - 40, "Bookshop Helper")
c.drawString(200, H - 40, "Help centre")
c.setFont("Helvetica-Bold", 20)
c.drawString(56, H - 90, "Delivery prices")
c.setFont("Helvetica", 11)
c.drawString(56, H - 116, "All prices are in GBP and include VAT.")
c.drawString(56, H - 131, "UK standard delivery is free over GBP 25.")
cols = [
    ("Zone", ["UK", "Europe", "Rest of world"]),
    ("Standard", ["GBP 3.99", "GBP 9.99", "GBP 14.99"]),
    ("Days", ["3-5", "7-10", "10-14"]),
    ("Express", ["GBP 5.99", "not available", "not available"]),
]
xs = [56, 140, 215, 262]
top = H - 180
for x, (head, cells) in zip(xs, cols):          # column by column
    c.setFont("Helvetica-Bold", 11)
    c.drawString(x, top, head)
    c.setFont("Helvetica", 11)
    for i, cell in enumerate(cells):
        c.drawString(x, top - 22 * (i + 1), cell)
c.setFont("Helvetica", 9)
c.drawString(56, 40, "Updated 1 September 2026")
c.drawString(200, 40, "Page 1 of 1")
c.save()

HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Track your order | Bookshop Helper</title>
<style>nav a { margin-right: 1em }</style>
<script>window.dataLayer = window.dataLayer || [];</script>
</head>
<body>
<a href="#main">Skip to content</a>
<div class="cookies">We use cookies to improve your visit.
<button>Accept all cookies</button></div>
<nav>
<a href="/help/delivery-uk">UK delivery</a>
<a href="/help/delivery-cost">Delivery charges</a>
<a href="/help/returns-books">Returns</a>
<a href="/help/refunds">Refunds</a>
<a href="/help/gift-cards">Gift cards</a>
<a href="/help/contact">Contact us</a>
</nav>
<main id="main">
<h1>Track your order</h1>
<p>We email a link to track it when it ships.</p>
<p>The first update can take 24 hours.</p>
<p>No change for 5 working days? Contact us.</p>
</main>
<aside>
<h2>Popular questions</h2>
<ul>
<li><a href="/help/delivery-cost">Is UK delivery free?</a></li>
<li><a href="/help/refunds">When will my refund arrive?</a></li>
<li><a href="/help/returns-books">How do I return a book?</a></li>
</ul>
</aside>
<footer>
<p>Free UK delivery on orders over GBP 25. Free returns within 30 days.</p>
<p>&copy; 2026 Bookshop Helper. All prices in GBP.</p>
</footer>
<script>trackPage("help/track-order");</script>
</body>
</html>
"""
open("track-order.html", "w").write(HTML)
