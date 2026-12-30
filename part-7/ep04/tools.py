"""Bookshop Helper, Agents #4: one bad tool, one good tool.

Both read the same made-up shop files in ../shared. Nothing here calls
a model. JSON Schema validation is real (the jsonschema package).
"""
import json, re, sys, pathlib
from jsonschema import Draft202012Validator

HERE = pathlib.Path(__file__).parent  # shared/ beside us, or ../shared
sys.path.insert(0, str(HERE / "shared" if (HERE / "shared").exists()
                       else HERE.parent / "shared"))
from shop import _load, get_order  # real data, real lookup

# ---------- the bad tool ----------
BAD = {"name": "lookup",                # vague name
       "input_schema": {"type": "object"}}  # no description, any input


def lookup(args):
    ref = args["ref"]                   # a key nobody was told about
    return {"orders": _load("orders.json"),       # everything, raw
            "customers": _load("customers.json")}


def run_bad(args):
    try:
        return json.dumps(lookup(args)), False
    except Exception as e:              # what a bare wrapper sends back
        return f"{type(e).__name__}: {e}", True


# ---------- the good tool ----------
GOOD = {
    "name": "get_order_status",
    "description": (
        "Look up one shop order by its id. "
        "Returns status, placed date, items and "
        "delivery date if delivered. Use it when a "
        "customer asks where an order is. Ids look "
        "like BK-1004. No prices or customer details."),
    "input_schema": {
        "type": "object",
        "properties": {"order_id": {
            "type": "string",
            "pattern": "^BK-[0-9]{4}$",
            "description": "e.g. BK-1004"}},
        "required": ["order_id"],
        "additionalProperties": False}}

check = Draft202012Validator(GOOD["input_schema"])


def get_order_status(order_id):
    o = get_order(order_id)
    if "error" in o:
        return {"error": f"No order {order_id}. Ask for the id again."}
    out = {"order_id": o["id"], "status": o["status"],
           "placed": o["placed"],
           "items": [f'{i["qty"]} x {i["title"]}' for i in o["items"]]}
    if o["delivered"]:
        out["delivered"] = o["delivered"]
    return out


def fix_hint(err):
    """Turn a schema error into an error that says how to fix it."""
    if err.validator == "required":
        return 'Missing order_id. Send {"order_id": "BK-1004"}.'
    if err.validator == "pattern":
        return "order_id: use BK- then 4 digits, e.g. BK-1004"
    if err.validator == "additionalProperties":
        return "Only one field is allowed: order_id."
    return "Send {\"order_id\": \"BK-1004\"}."


def run_good(args):
    errs = list(check.iter_errors(args))
    if errs:
        return fix_hint(errs[0]), True
    out = get_order_status(**args)
    return json.dumps(out), "error" in out


NAME_RULE = r"^[a-zA-Z0-9_-]{1,128}$"   # from the tool use docs
RUN = {"lookup": run_bad, "get_order_status": run_good}
