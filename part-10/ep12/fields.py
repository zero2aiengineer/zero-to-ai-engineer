"""Exact match versus normalised match, field by field (See and Hear #12)."""
import re
from datetime import datetime
from decimal import Decimal, InvalidOperation

FIELDS = ["merchant", "date", "order_id", "items", "total"]
DATE_FORMATS = ["%Y-%m-%d", "%d/%m/%Y", "%d %b %Y", "%b %d, %Y"]   # UK slips: day first


def exact(pred, truth):
    return str(pred) == str(truth)


def words(s):
    return re.sub(r"[^a-z0-9]+", " ", str(s).casefold()).strip()


def iso_date(s):
    for f in DATE_FORMATS:
        try:
            return datetime.strptime(str(s).strip(), f).date().isoformat()
        except ValueError:
            pass
    return None


def gbp(s):
    s = str(s).replace("£", "").replace("GBP", "").replace(",", "").strip()
    try:
        return Decimal(s).quantize(Decimal("0.01"))
    except InvalidOperation:
        return None


def item_key(x):
    if isinstance(x, dict):
        return (x["qty"], words(x["title"]), gbp(x["line_gbp"]))
    m = re.match(r"(\d+) x (.+) (\S+)$", x)            # OCR line "2 x Title 25.00"
    return (int(m[1]), words(m[2]), gbp(m[3])) if m else None


NORM = {"merchant": words, "date": iso_date, "order_id": lambda s: words(s),
        "items": lambda xs: sorted(map(item_key, xs or []), key=str), "total": gbp}


def normalised(field, pred, truth):
    if pred is None:
        return False
    return NORM[field](pred) == NORM[field](truth)


def truth_fields(t):
    return {"merchant": t["merchant"], "date": t["date"], "order_id": t["order_id"],
            "items": t["items"], "total": t["total_gbp"]}


def ocr_fields(o):
    return {k: o[k] for k in ["merchant", "date", "order_id", "items", "total"]}


def model_fields(m):
    return {"merchant": m["merchant"], "date": m["date"], "order_id": m["order_id"],
            "items": m["items"], "total": m["total_gbp"]}
