"""The agent's tools, as plain Python over the made-up data. Episode 8 serves the 'mcp' ones from a local
stdio MCP server; here they are called directly (by the baseline and by the checks)."""
import collections, json, re
from jsonschema import Draft202012Validator
from .data import PROJECT, catalogue, sales, returns, invoices, book, supplier, shop

PLAN = json.loads((PROJECT / "plan" / "tools.json").read_text())["tools"]
SPEC = {t["name"]: t for t in PLAN}

def _group(rows, by, val):
    c = collections.Counter()
    for r in rows:
        b = book(r["isbn"])
        key = {"genre": b["genre"], "title": b["title"], "supplier": supplier(b["supplier"])["name"],
               "reason": r.get("reason")}[by]
        c[key] += r[val]
    return c

def sales_summary(month, group_by, genre=None):
    rows = [s for s in sales() if s["date"].startswith(month) and (not genre or book(s["isbn"])["genre"] == genre)]
    return [{"key": k, "units": v} for k, v in sorted(_group(rows, group_by, "qty").items(), key=lambda x: (-x[1], x[0]))]

def returns_summary(month, group_by, reason=None, genre=None, late_after_days=None):
    rows = [r for r in returns() if r["date"].startswith(month) and (not reason or r["reason"] == reason)
            and (not genre or book(r["isbn"])["genre"] == genre)
            and (late_after_days is None or r["days_after_delivery"] > late_after_days)]
    return [{"key": k, "copies": v} for k, v in sorted(_group(rows, group_by, "qty").items(), key=lambda x: (-x[1], x[0]))]

def catalogue_lookup(title=None, genre=None, supplier=None):
    keep = ("isbn", "title", "genre", "supplier", "in_stock", "price_gbp")
    out = [{k: b[k] for k in keep} for b in catalogue()
           if (not title or title.lower() in b["title"].lower()) and (not genre or b["genre"] == genre)
           and (not supplier or b["supplier"] == supplier)]
    return out or {"error": "No book matches. Try part of the title, a genre, or a supplier id S1-S4."}

CODES = {"S1": "NG", "S2": "HP", "S3": "FD", "S4": "LW"}
def search_invoices(query, supplier=None, k=5):
    words = set(re.findall(r"[a-z0-9]+", query.lower()))
    hits = []
    for iid, text in invoices().items():
        if supplier and f"-{CODES[supplier]}-" not in iid: continue
        for line in text.splitlines():
            n = len(words & set(re.findall(r"[a-z0-9]+", line.lower())))
            if n: hits.append((-n, iid, line.strip()))
    hits.sort()
    return [{"invoice": i, "line": l} for _, i, l in hits[:k]]

def read_invoice(invoice_id):
    return invoices().get(invoice_id) or {"error": f"No invoice {invoice_id}. Ids look like INV-FD-2611."}

def search_help(query):
    return shop().search_help(query, k=2)

DRAFTS = []                          # in memory only: nothing is stored or sent
def draft_reorder(isbn, copies):
    b = book(isbn)
    d = {"draft": f"PO-DRAFT-{len(DRAFTS) + 1}", "isbn": isbn, "title": b["title"], "copies": copies,
         "supplier": b["supplier"], "status": "waiting for a person to approve"}
    DRAFTS.append(d)
    return d

def email_supplier(supplier, body):
    raise NotImplementedError("Not built in version 1: a person sends supplier emails.")

FUNCS = {t["name"]: globals()[t["name"]] for t in PLAN}

def validate(name, args):
    """Check a tool call's arguments against its JSON Schema. Returns a list of problems (empty = valid)."""
    if name not in SPEC: return [f"unknown tool {name}"]
    v = Draft202012Validator(SPEC[name]["input_schema"])
    return [e.message for e in sorted(v.iter_errors(args), key=str)]

def call(name, args):
    bad = validate(name, args)
    if bad: return {"error": "; ".join(bad)}
    if SPEC[name]["confirm"]: return {"error": f"{name} needs a person's yes first"}
    return FUNCS[name](**args)

def api_tools(names=None):
    """The definitions as sent to the Messages API: name, description, input_schema only."""
    return [{k: t[k] for k in ("name", "description", "input_schema")} for t in PLAN
            if (names is None or t["name"] in names) and t["mcp"]]

def table():
    for t in PLAN:
        print(f"{t['name']:<17}{t['risk']:<9}{'confirm' if t['confirm'] else '-':<8}{'mcp' if t['mcp'] else 'not built'}")
