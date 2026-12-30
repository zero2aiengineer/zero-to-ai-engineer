"""What is inside each PDF: pages, bytes, and the text layer pypdf can read."""
import os
from pypdf import PdfReader

def info(path):
    """(pages, bytes)"""
    return len(PdfReader(path).pages), os.path.getsize(path)

def text(path, page):
    p = PdfReader(path).pages[page]
    return p.extract_text()

def size(path):
    return os.path.getsize(path)
