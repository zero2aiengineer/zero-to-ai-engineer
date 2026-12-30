"""Plan files: eval set, targets, risks, and the checks that keep them honest."""
import ast, json, pathlib, yaml
from .pages import PROJECT, load_pages
PLAN = PROJECT / "plan"
COURSE = PROJECT.parents[2]          # the course folder (zero-to-ai-engineer)

def load_evalset(path=PLAN / "evalset.jsonl"):
    return [json.loads(l) for l in pathlib.Path(path).read_text().splitlines() if l.strip()]

def targets(path=PLAN / "metrics.yaml"):
    return yaml.safe_load(pathlib.Path(path).read_text())

def norm(s): return " ".join(s.lower().split())

def verify(rows, pages=None):
    """Every in-scope row: its source page exists, is public, and contains the expected answer."""
    pages = {p["id"]: p for p in (pages or load_pages())}
    bad = []
    for r in rows:
        if r["kind"] == "out":
            continue
        p = pages.get(r["source"])
        if p is None:
            bad.append(f"{r['id']}: no page {r['source']}")
        elif p.get("audience") != "public" or p.get("status") == "archived":
            bad.append(f"{r['id']}: {r['source']} is not public and current")
        elif norm(r["answer"]) not in norm(p["text"]):
            bad.append(f"{r['id']}: {r['answer']!r} not in {r['source']}")
    n = sum(r["kind"] == "in" for r in rows)
    return {"checked": n, "ok": n - len(bad), "problems": bad}

def load_risks(path=PLAN / "risks.yaml"):
    return yaml.safe_load(pathlib.Path(path).read_text())

def found(check):
    """True if the file exists and defines a function with that name (not that it passes)."""
    path, fn = check.split("::")
    f = COURSE / path
    if not f.exists():
        return False
    tree = ast.parse(f.read_text())
    return any(isinstance(n, ast.FunctionDef) and n.name == fn for n in ast.walk(tree))

def linked(risks):
    for r in risks:
        mark = "found" if found(r["check"]) else "MISSING"
        short = "/".join(r["check"].split("/")[-2:])
        print(f"{r['id']} {r['owasp'][:5]} {short:31} {mark}")

def tree(root=PROJECT):
    """The project skeleton: every file except caches and results."""
    for f in sorted(root.rglob("*")):
        if f.is_file() and "__pycache__" not in f.parts and f.parent.name != "results":
            print(f.relative_to(root))
