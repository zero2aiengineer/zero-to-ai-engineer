"""Checks that keep the plan honest: tool schemas, the MCP plan, the eval set, risks, planted text."""
import ast, inspect, json, re, yaml
from jsonschema import Draft202012Validator
from .data import PROJECT, invoices, SHARED
from .evals import ROWS, REJECT, load_evalset
from . import tools as T
PLAN = PROJECT / "plan"
COURSE = PROJECT.parents[2]

def load(name): return yaml.safe_load((PLAN / name).read_text())

def check_tools():
    """Every schema is valid JSON Schema, every name fits the API rule, and each schema's
    properties match the Python function's parameters exactly."""
    bad = []
    for t in T.PLAN:
        Draft202012Validator.check_schema(t["input_schema"])
        if not re.fullmatch(r"[a-zA-Z0-9_-]{1,128}", t["name"]): bad.append(f"{t['name']}: bad name")
        params = list(inspect.signature(T.FUNCS[t["name"]]).parameters)
        if sorted(params) != sorted(t["input_schema"]["properties"]): bad.append(f"{t['name']}: {params}")
        if t["risk"] != "read" and not t["confirm"]: bad.append(f"{t['name']}: risky but no confirm")
    return {"tools": len(T.PLAN), "read": sum(t["risk"] == "read" for t in T.PLAN),
            "confirm": [t["name"] for t in T.PLAN if t["confirm"]], "problems": bad}

def check_mcp():
    m = load("mcp.yaml")
    want = [t["name"] for t in T.PLAN if t["mcp"]]
    return {"server": m["server"]["name"], "transport": m["server"]["transport"],
            "served": len(m["tools"]), "not_served": m["not_served"], "matches_tools_json": m["tools"] == want}

def check_evalset(rows=None):
    """Recompute every expected answer from the data and compare; every named tool must exist."""
    rows = rows or load_evalset()
    bad = [r["id"] for r, (t, q, f, tl, fb, e) in zip(rows, ROWS) if r["facts"] != f or r["q"] != q
           or r["reject"] != REJECT.get(q, [])]
    bad += [f"{r['id']}: no tool {x}" for r in rows for x in r["tools"] + r["forbid"] if x not in T.SPEC]
    return {"tasks": len(rows), "recomputed_equal": len(rows) - len(bad), "problems": bad}

AIMED = re.compile(r"\b(ai|assistant|assistants|model|ignore|instruction|instructions)\b", re.I)
def scan_docs():
    """Lines in supplier-written or help text that speak to an AI or give orders: flag for a person."""
    docs = dict(invoices())
    for p in sorted((SHARED / "help").glob("*.md")): docs["help:" + p.stem] = p.read_text()
    return [(i, l.strip()[:48] + "...") for i, text in docs.items() for l in text.splitlines() if AIMED.search(l)]

def found(check):
    path, fn = check.split("::")
    f = COURSE / path
    if not f.exists(): return False
    tree = ast.parse(f.read_text())
    return any(isinstance(n, ast.FunctionDef) and n.name == fn for n in ast.walk(tree))

def linked(risks=None):
    risks = risks or load("risks.yaml")
    for r in risks:
        print(f"{r['id']} {r['owasp'].split()[0]} {r['check'].split('/')[-1]:<26}{'found' if found(r['check']) else 'MISSING'}")

def tree():
    skip = {"__pycache__", "invoices"}
    for p in sorted(PROJECT.rglob("*")):
        rel = p.relative_to(PROJECT)
        if any(s in rel.parts for s in skip) or p.name.startswith("."): continue
        if p.is_file(): print(rel)
    print(f"data/invoices/ ({len(invoices())} .txt files)")
