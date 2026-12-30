import json, math, re
from jsonschema import Draft202012Validator as V
def exact(out, gold):
    return out.strip().lower() == gold.lower()
def matches(out, pattern):
    return re.search(pattern, out) is not None
def form_errors(s, sch):
    return list(V(sch).iter_errors(json.loads(s)))
def subtotal_ok(form, tol=0.005):
    total = sum(i["qty"] * i["price_gbp"]
                for i in form["items"])
    return math.isclose(total, form["subtotal_gbp"],
                        abs_tol=tol)
def short(out, limit=120):
    return len(out.split()) < limit
