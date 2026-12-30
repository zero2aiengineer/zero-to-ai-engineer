"""Retrieval: find help pages for a question."""
import pathlib, re

HELP = pathlib.Path(__file__).parents[2] / "shared" / "help"
STOP = {"a", "and", "does", "for", "how", "is", "it", "my",
        "of", "the", "to", "will"}


def words(text):
    ws = re.findall(r"[a-z0-9]+", text.lower())
    return {w.removesuffix("s") if len(w) > 3 else w
            for w in ws} - STOP


def pages():
    for p in sorted(HELP.glob("*.md")):
        head, body = p.read_text().split("---", 2)[1:]
        meta = dict(l.split(": ", 1) for l in head.strip().splitlines())
        if meta.get("status") == "archived":
            continue
        if meta.get("audience") == "staff":
            continue
        yield {"id": meta["id"], "title": meta["title"],
               "text": body.strip()}


def search(question, k=2):
    q = words(question)
    scored = [(len(q & words(p["title"] + " " + p["text"])), p)
              for p in pages()]
    scored.sort(key=lambda s: -s[0])
    return [p for _, p in scored[:k]]
