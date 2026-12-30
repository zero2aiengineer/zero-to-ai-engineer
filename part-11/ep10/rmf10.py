"""Safe AI #10: a risk register for Bookshop Helper, mapped to the NIST AI RMF.
register.yaml -> checked rows -> table, Markdown file, coverage, gaps, next actions.
Owners and scores are made up. Subcategory IDs: NIST AI 100-1 (AI RMF 1.0, Jan 2023).
Risk names: NIST AI 600-1 (Generative AI Profile, July 2024). Education, not legal advice."""
import ast, json, os, pathlib
import yaml

HERE = pathlib.Path(__file__).parent
CODE = pathlib.Path(os.environ.get("CODE", HERE.parent))   # part-11-safety/code
RMF = json.loads((HERE / "rmf_1_0.json").read_text())
SUBS = RMF["subcategories"]                                 # 72 IDs, e.g. 'MAP 1.1'
FUNCTIONS = ["GOVERN", "MAP", "MEASURE", "MANAGE"]
SHORT = {"GOVERN": "GV", "MAP": "MP", "MEASURE": "MS", "MANAGE": "MG"}

def count():
    return {f: sum(s.split()[0] == f for s in SUBS) for f in FUNCTIONS}

def problems(row):
    """What is wrong with one register row (empty list = fine)."""
    p = []
    if row["sub"] not in SUBS:
        p.append(f"{row['sub']} is not in AI RMF 1.0")
    elif row["function"] != row["sub"].split()[0]:
        p.append(f"{row['sub']} is not in {row['function']}")
    if row["nist"] not in RMF["genai_risks"]:
        p.append(f"{row['nist']!r} is not a 600-1 risk name")
    if not all(1 <= x <= 5 for x in row["score"]):
        p.append("scores must be 1 to 5")
    return p

def load(path="register.yaml"):
    cfg = yaml.safe_load((HERE / path).read_text())
    bad = {r["id"]: problems(r) for r in cfg["risks"] if problems(r)}
    if bad:
        raise ValueError(bad)
    return cfg["risks"]

def target(path="register.yaml"):
    return yaml.safe_load((HERE / path).read_text())["target"]

def found(test):
    """Does 'epNN/file.py::name' name a function that really exists?"""
    if not test:
        return False
    file, name = test.split("::")
    tree = ast.parse((CODE / file).read_text())
    return any(isinstance(n, ast.FunctionDef) and n.name == name
               for n in ast.walk(tree))

def evidence(rows):
    named = [r for r in rows if r["test"]]
    return {"tests named": len(named),
            "found": sum(found(r["test"]) for r in named),
            "missing": [r["id"] for r in named if not found(r["test"])]}

def li(r): return r["score"][0] * r["score"][1]

def short(sub):
    f, n = sub.split()
    return f"{SHORT[f]} {n}"

def table(rows):
    print(f"{'id':4}{'sub':9}{'LxI':>3}  {'owner':13}test")
    for r in rows:
        t = r["test"].split("::")[-1] if r["test"] else "-"
        print(f"{r['id']:4}{short(r['sub']):9}{li(r):3}  {r['owner'] or '-':13}{t}")

COLS = ["id", "risk", "nist", "function", "sub", "owner", "control", "test", "score"]
def write_md(rows, path="register.md"):
    head = ["# Bookshop Helper risk register", "",
            "Owners and scores are made up. IDs: NIST AI 100-1; risk names: NIST AI 600-1.",
            "Education, not legal advice.", "",
            "| " + " | ".join(COLS + ["L x I", "test found"]) + " |",
            "|" + "---|" * (len(COLS) + 2)]
    body = []
    for r in rows:
        cells = [str(r[c]) if c != "score" else f"{r[c][0]} x {r[c][1]}" for c in COLS]
        cells = [c or "-" for c in cells] + [str(li(r)), "yes" if found(r["test"]) else "no"]
        body.append("| " + " | ".join(cells) + " |")
    (HERE / path).write_text("\n".join(head + body) + "\n")
    return path, len(body)

def covered(rows):
    """Subcategories with a control AND a test we found in code."""
    return {r["sub"] for r in rows if r["control"] and found(r["test"])}

def coverage(rows):
    have = covered(rows)
    for f, n in count().items():
        k = sum(s.split()[0] == f for s in have)
        print(f"{f:8}{k:3} / {n}")
    print(f"{'total':8}{len(have):3} / {len(SUBS)}")

def gaps(rows, want):
    return [s for s in want if s not in covered(rows)]

def next_actions(rows, n=6):
    todo = []
    for r in rows:
        need = [w for w, ok in [("owner", r["owner"]), ("control", r["control"]),
                                ("test", found(r["test"]))] if not ok]
        if need:
            todo.append((li(r), r["id"], short(r["sub"]), need))
    todo.sort(key=lambda x: (-x[0], x[1]))
    for s, i, sub, need in todo[:n]:
        print(f"{i} {sub:8}{s:3}  add {', '.join(need)}")
    return len(todo)
