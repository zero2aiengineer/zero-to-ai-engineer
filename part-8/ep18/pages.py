"""All 20 help pages from the shared made-up shop (archived and staff pages too:
the digest is for staff)."""
import pathlib
HELP = pathlib.Path(__file__).parent / "help"


def all_pages():
    out = []
    for p in sorted(HELP.glob("*.md")):
        head, body = p.read_text().split("---", 2)[1:]
        meta = dict(l.split(": ", 1) for l in head.strip().splitlines())
        out.append({"id": meta["id"], "title": meta["title"], "text": body.strip()})
    return out
