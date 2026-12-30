"""RAG #13: parse a web page and a PDF price table into clean text.

Runs inside code/shared (help/, track-order.html, delivery-prices.pdf).
Search is real BM25 (rank_bm25), tokens as in RAG #3. No model is called.
Prices in the shop are GBP."""
import re, pathlib
from bs4 import BeautifulSoup
from pypdf import PdfReader
from rank_bm25 import BM25Okapi

def tokens(text):
    return re.findall(r"\w+(?:-\w+)*", text.lower())

docs = {f.stem: f.read_text().split("---")[2]
        for f in sorted(pathlib.Path("help").glob("*.md"))}

# --- web pages ---
html = open("track-order.html").read()
soup = BeautifulSoup(html, "html.parser")
text = soup.get_text("\n", strip=True)
CLUTTER = ["nav", "aside", "footer"]

def clean_html(html):
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup.find_all(CLUTTER):
        tag.decompose()
    main = soup.find("main") or soup.body
    return main.get_text("\n", strip=True)

# --- PDFs ---
reader = PdfReader("delivery-prices.pdf")
page = reader.pages[0]
plain = page.extract_text()

def pdf_text(page):
    return page.extract_text(
        extraction_mode="layout",
        layout_mode_space_vertically=False)

# --- tables ---
def table_rows(text, width=4):
    rows = []
    for line in text.splitlines():
        cells = re.split(r" {2,}", line.strip())
        if len(cells) == width:
            rows.append(cells)
    return rows

def row_text(head, row):
    return "\n".join(
        f"{h}: {c}" for h, c in zip(head, row))

def row_texts(rows):
    head, *body = rows
    return [row_text(head, r) for r in body]

# --- search: BM25 over a dict of id -> text, top k ids ---
def search(pages, q, k=3):
    ids = list(pages)
    bm25 = BM25Okapi([tokens(t) for t in pages.values()])
    s = bm25.get_scores(tokens(q))
    return [ids[j] for j in s.argsort()[::-1][:k]]
