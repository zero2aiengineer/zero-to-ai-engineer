"""Checks that keep the plan honest."""
import ast, yaml
from .data import PROJECT
PLAN = PROJECT / "plan"
COURSE = PROJECT.parents[2]

def load(name): return yaml.safe_load((PLAN / name).read_text())

def targets():
    for k, v in load("metrics.yaml").items():
        (rule, val), = v.items()
        print(f"{k:<17}{rule:<19}{val}")

def check_fallback(f=None):
    """The threshold is never picked on test or hard; every path ends in one of the six labels."""
    f = f or load("fallback.yaml")
    probs = []
    if any(w in f["threshold"]["pick_on"] for w in ("test", "hard")) and "never on test" not in f["threshold"]["pick_on"]:
        probs.append("threshold picked on a test set")
    if "large model" not in f["if_low_confidence"]: probs.append("no large-model fallback")
    if "other" not in f["if_large_model_fails"]: probs.append("no route when the large model fails")
    if any("text" == x for x in f["log"]): probs.append("raw text logged")
    return probs

def found(check):
    path, fn = check.split("::")
    p = COURSE / path
    return p.exists() and any(isinstance(n, ast.FunctionDef) and n.name == fn for n in ast.walk(ast.parse(p.read_text())))

def linked(risks=None):
    for r in risks or load("risks.yaml"):
        print(f"{r['id']} {r['check'].split('/')[-1]:<34}{'found' if found(r['check']) else 'MISSING'}")

def tree():
    for p in sorted(PROJECT.rglob("*")):
        rel = p.relative_to(PROJECT)
        if "__pycache__" in rel.parts or p.name.startswith(".") or not p.is_file(): continue
        print(rel)
