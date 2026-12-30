"""Reference tools for the made-up shop. Episodes may copy and adapt these; never edit this file.
All data is made up. Prices are GBP (a UK shop). 'Today' in the shop is fixed at 2026-12-24."""
import json, pathlib
HERE = pathlib.Path(__file__).parent
TODAY = "2026-12-24"
def _load(name): return json.loads((HERE / name).read_text())

def get_order(order_id: str) -> dict:
    for o in _load("orders.json"):
        if o["id"] == order_id.strip().upper():
            return o
    return {"error": f"No order {order_id}. Order ids look like BK-1001."}

def check_stock(title: str) -> dict:
    t = title.lower()
    hits = [s for s in _load("stock.json") if t in s["title"].lower()]
    return hits[0] if hits else {"error": f"No book matching '{title}'."}

def search_help(query: str, k: int = 2) -> list:
    """Plain word-overlap search over help pages (archived pages skipped). Returns [{'id','title','text'}]."""
    words = set(query.lower().split())
    pages = []
    for p in sorted((HERE / "help").glob("*.md")):
        raw = p.read_text(); head, body = raw.split("---", 2)[1:]
        meta = dict(l.split(": ", 1) for l in head.strip().splitlines())
        if meta.get("status") == "archived" or meta.get("audience") == "staff":
            continue
        score = len(words & set(body.lower().split()))
        pages.append((score, meta["id"], meta["title"], body.strip()))
    pages.sort(key=lambda x: -x[0])
    return [{"id": i, "title": t, "text": b} for _, i, t, b in pages[:k]]

def issue_refund(order_id: str, amount_gbp: float) -> dict:
    """Side effect in real life! Here it only returns a made-up confirmation; nothing is stored."""
    o = get_order(order_id)
    if "error" in o: return o
    if amount_gbp > o["total_gbp"]:
        return {"error": f"Refund {amount_gbp} is more than the order total {o['total_gbp']}."}
    return {"ok": True, "order": o["id"], "refunded_gbp": round(amount_gbp, 2), "ref": "RF-" + o["id"][3:]}
