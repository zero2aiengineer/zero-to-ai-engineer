"""The whole parser, as on the recap card (the 15 lines marked # card)."""
import re
from bs4 import BeautifulSoup
from pypdf import PdfReader
CLUTTER = ["nav", "aside", "footer"]

def table_rows(text, width=4):
    rows = []
    for line in text.splitlines():
        cells = re.split(r" {2,}", line.strip())
        if len(cells) == width:
            rows.append(cells)
    return rows

def row_texts(rows):
    head, *body = rows
    return ["\n".join(f"{h}: {c}" for h, c in zip(head, r)) for r in body]

def clean_html(html):                                # card
    soup = BeautifulSoup(html, "html.parser")       # card
    for tag in soup.find_all(CLUTTER):              # card
        tag.decompose()                             # card
    main = soup.find("main") or soup.body           # card
    return main.get_text("\n", strip=True)          # card
def pdf_text(page):                                  # card
    return page.extract_text(                       # card
        extraction_mode="layout",                   # card
        layout_mode_space_vertically=False)         # card
web = clean_html(open("track-order.html").read())    # card
page = PdfReader("delivery-prices.pdf").pages[0]     # card
rows = table_rows(pdf_text(page))                    # card
chunks = [web] + row_texts(rows)                     # card
print(len(chunks), "chunks")                         # card
for c in chunks:
    print("---"); print(c)
