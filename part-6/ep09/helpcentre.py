"""Load the Bookshop Helper help pages (same text as RAG #4: title + ". " + body)."""
from pathlib import Path

HELP = Path(__file__).resolve().parent.parent / "shared" / "help"
if not HELP.exists():
    HELP = Path(__file__).resolve().parents[1] / "shared/help"


def load_pages(folder=HELP):
    pages = []
    for f in sorted(Path(folder).glob("*.md")):
        _, front, body = f.read_text().split("---", 2)
        meta = dict(line.split(": ", 1) for line in front.strip().splitlines())
        pages.append({"id": meta["id"], "status": meta.get("status", "live"),
                      "text": meta["title"] + ". " + body.strip()})
    return pages


pages = load_pages()
ids = [p["id"] for p in pages]
texts = [p["text"] for p in pages]
status = [p["status"] for p in pages]
page = dict(zip(ids, texts))
