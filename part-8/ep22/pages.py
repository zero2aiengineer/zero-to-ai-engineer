"""Help pages and the helper's search index (Production #22). All made up."""
import json, pathlib, re
HERE = pathlib.Path(__file__).parent
SHARED = HERE.parent / "shared" / "help"     # pages as they were on 2026-11-30
LIVE = HERE / "help_v2"                      # pages as they are today
WORD = re.compile(r"[a-z0-9]+")


def read_pages(folder):
    out = {}
    for p in sorted(pathlib.Path(folder).glob("*.md")):
        head, body = p.read_text().split("---", 2)[1:]
        meta = dict(l.split(": ", 1) for l in head.strip().splitlines())
        if meta.get("status") == "archived" or meta.get("audience") == "staff":
            continue
        out[meta["id"]] = {"updated": meta["updated"], "text": body.strip()}
    return out


def build_index(folder, built, path):
    """Snapshot the pages into a JSON index, stamped with its build date."""
    idx = {"built": built, "pages": read_pages(folder)}
    pathlib.Path(path).write_text(json.dumps(idx, indent=1))
    return len(idx["pages"])


def search(idx, question, k=2):
    q = set(WORD.findall(question.lower()))
    scored = [(len(q & set(WORD.findall((pid + " " + p["text"]).lower()))), pid)
              for pid, p in idx["pages"].items()]
    scored.sort(key=lambda x: (-x[0], x[1]))
    return [pid for s, pid in scored[:k] if s > 0]
