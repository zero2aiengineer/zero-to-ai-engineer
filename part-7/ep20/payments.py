"""A tiny local "payments" store for Agents #20 (made up, GBP).

Every refund becomes a row in payments.json. With an idempotency key,
a repeat of the same request returns the saved result instead of paying
again; the same key with different details is refused.
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "shared"))
from shop import issue_refund as check_refund  # validation only

DB = pathlib.Path("payments.json")


def rows():
    return json.loads(DB.read_text()) if DB.exists() else []


def refund(order_id, amount_gbp, key=None):
    db, same = rows(), (order_id, amount_gbp)
    for r in db:
        if not key or r["key"] != key:
            continue
        if (r["order"], r["gbp"]) != same:
            return {"error": "key reused: new details"}
        return {**r, "replayed": True}   # saved result
    ok = check_refund(order_id, amount_gbp)
    if "error" in ok:
        return ok
    r = {"ref": f"RF-{len(db) + 1:03d}", "order": order_id,
         "gbp": amount_gbp, "key": key}
    DB.write_text(json.dumps(db + [r]))        # money moves here
    return r


def total():
    return round(sum(r["gbp"] for r in rows()), 2)


def reset():
    DB.unlink(missing_ok=True)
