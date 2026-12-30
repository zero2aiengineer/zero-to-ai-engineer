"""Load the Bookshop Helper help pages: ids, texts and metadata."""
from pathlib import Path

HELP = Path(__file__).parent / "help"


def load(folder=HELP):
    """Read each page: front matter (id, title, updated...) plus text."""
    pages = {}
    for f in sorted(folder.glob("*.md")):
        _, head, body = f.read_text().split("---", 2)
        meta = dict(line.split(": ", 1) for line in head.strip().splitlines())
        meta["text"] = body.strip()
        pages[meta["id"]] = meta
    return pages


pages = load()
ids = list(pages)
texts = [p["title"] + ". " + p["text"] for p in pages.values()]
metas = [{k: v for k, v in p.items() if k != "text"} for p in pages.values()]
