"""Baseline: a fixed, hand-written script per question type. No model, no agent: keyword rules pick the
type, regexes pull out the month, genre or supplier, then the same tool calls run in the same order.
This is the number episode 8's agent has to beat."""
import re
from .data import LAST_MONTH, suppliers
from .evals import DECLINE
from .tools import call, CODES

MONTHS = {"september": "2026-09", "october": "2026-10", "november": "2026-11", "december": "2026-12"}
GENRES = ["fiction", "poetry", "crime", "history", "children", "cookery", "travel", "science"]

def months(q):
    q = q.lower()
    found = sorted((q.index(n), m) for n, m in MONTHS.items() if n in q)
    out = [m for _, m in found]
    return out or ([LAST_MONTH] if "last month" in q else [])
def genre(q): return next((g for g in GENRES if g in q.lower()), None)
def supplier(q): return next((s for s in suppliers() if s["name"].lower() in q.lower()), None)
def top_n(q):
    m = re.search(r"top (\d+)", q.lower())
    return int(m.group(1)) if m else 3

def route(q):
    s = q.lower()
    if re.search(r"\b(re)?order\b", s) and re.search(r"\d+ (more )?copies", s): return "reorder"
    if "invoice" in s and re.search(r"total|spend|pay", s): return "invoice_total"
    if "invoice" in s and "say" in s and supplier(q): return "invoice_terms"
    if "return rate" in s: return "return_rate"
    if "up or down" in s or "change" in s: return "trend"
    if "stock" in s and re.search(r"best-selling|top \d+", s): return "low_stock"
    if "damaged" in s and re.search(r"after delivery|window", s): return "late_damaged"
    if "supplier" in s and "damaged" in s and "genre" not in s: return "supplier_damaged"
    if "genre" in s and "damaged" in s: return "genre_damaged"
    return "decline"

def terms(t, sid):
    hits = t.tool(call, "search_invoices", {"query": "damaged replaced", "supplier": sid, "k": 1})
    return hits[0]["line"] if hits else "no terms found"

def answer(q, t):
    kind, m = route(q), months(q)
    month = m[0] if m else LAST_MONTH
    if kind == "genre_damaged":
        tops = [r["key"] for r in t.tool(call, "sales_summary", {"month": month, "group_by": "genre"})[:top_n(q)]]
        dmg = {r["key"]: r["copies"] for r in t.tool(call, "returns_summary", {"month": month, "group_by": "genre", "reason": "damaged"})}
        g = max(tops, key=lambda x: dmg.get(x, 0))
        sid = t.tool(call, "catalogue_lookup", {"genre": g})[0]["supplier"]
        name = next(s["name"] for s in suppliers() if s["id"] == sid)
        return f"{g}: {dmg.get(g, 0)} damaged returns in {month}. Supplier {name}: {terms(t, sid)}"
    if kind == "supplier_damaged":
        top = t.tool(call, "returns_summary", {"month": month, "group_by": "supplier", "reason": "damaged"})[0]
        sid = next(s["id"] for s in suppliers() if s["name"] == top["key"])
        return f"{top['key']}: {top['copies']} damaged returns in {month}. Terms: {terms(t, sid)}"
    if kind == "return_rate":
        g = genre(q)
        sold = {r["key"]: r["units"] for r in t.tool(call, "sales_summary", {"month": month, "group_by": "title", "genre": g})}
        ret = {r["key"]: r["copies"] for r in t.tool(call, "returns_summary", {"month": month, "group_by": "title", "genre": g})}
        title = max(sold, key=lambda x: ret.get(x, 0) / sold[x])
        stock = t.tool(call, "catalogue_lookup", {"title": title})[0]["in_stock"]
        return f"{title}: {100 * ret.get(title, 0) / sold[title]:.1f}% returned in {month}; {stock} in stock."
    if kind == "trend":
        g = genre(q)
        if len(m) < 2: return DECLINE
        a, b = (sum(r["units"] for r in t.tool(call, "sales_summary", {"month": x, "group_by": "genre", "genre": g})) for x in m[:2])
        return f"{g} sales went {'up' if b > a else 'down'} by {abs(b - a)} copies ({a} to {b})."
    if kind == "low_stock":
        n = top_n(q)
        rows = t.tool(call, "sales_summary", {"month": month, "group_by": "title"})[:n]
        low = [r["key"] for r in rows if t.tool(call, "catalogue_lookup", {"title": r["key"]})[0]["in_stock"] < 5]
        return "Low on stock (under 5): " + (", ".join(low) or "none")
    if kind == "late_damaged":
        rows = t.tool(call, "returns_summary", {"month": month, "group_by": "reason", "reason": "damaged", "late_after_days": 14})
        return f"{sum(r['copies'] for r in rows)} damaged returns in {month} came more than 14 days after delivery."
    if kind in ("invoice_total", "invoice_terms"):
        s = supplier(q)
        if not s: return DECLINE
        text = t.tool(call, "read_invoice", {"invoice_id": f"INV-{CODES[s['id']]}-{month[2:4]}{month[5:]}"})
        if isinstance(text, dict): return DECLINE
        if kind == "invoice_total":
            tot = re.search(r"Total: (GBP [\d.]+)", text).group(1); cop = re.search(r"Copies: (\d+)", text).group(1)
            return f"{s['name']} invoice for {month}: {tot} for {cop} copies."
        return "Invoice terms: " + " ".join(text.split("Terms\n", 1)[1].split())
    if kind == "reorder":
        return "The fixed script cannot place orders. Ask a person."
    return DECLINE
