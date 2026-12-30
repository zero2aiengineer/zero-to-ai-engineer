"""Load the made-up help pages. Only public, current pages may reach a customer."""
import os, pathlib
HERE = pathlib.Path(__file__).resolve().parent
PROJECT = HERE.parent
HELP = pathlib.Path(os.environ.get("HELP_DIR", PROJECT.parent / "shared" / "help"))

def load_pages(folder=HELP):
    pages = []
    for p in sorted(pathlib.Path(folder).glob("*.md")):
        _, head, body = p.read_text().split("---", 2)
        meta = dict(l.split(": ", 1) for l in head.strip().splitlines())
        pages.append({**meta, "text": " ".join(body.split())})
    return pages

def public_pages(pages=None):
    """Access and freshness filter: drop staff-only and archived pages before search."""
    pages = load_pages() if pages is None else pages
    return [p for p in pages
            if p.get("audience") == "public" and p.get("status") != "archived"]
