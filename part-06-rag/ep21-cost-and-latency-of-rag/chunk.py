"""Two ways to cut a long page into chunks."""
import re


def by_size(text, size, overlap=0):
    """Fixed size in words; each chunk repeats the last `overlap` words."""
    words = text.split()
    step = size - overlap
    out = []
    for i in range(0, len(words), step):
        out.append(" ".join(words[i:i + size]))
        if i + size >= len(words):
            break
    return out


def by_heading(text):
    """One chunk per '## ' section, heading included."""
    return re.split(r"\n(?=## )", text)


def chunks(text, size=200):
    """Headings first, then a size cap for any section that is too long."""
    out = []
    for sec in by_heading(text):
        out += by_size(sec, size)
    return out
