"""Shop tools for Agents #6. Real Python over the shared made-up files.
Nothing is stored: replacement and order 'confirmations' are made up."""
import sys, pathlib
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE / "shared" if (HERE / "shared").exists()
                       else HERE.parent / "shared"))
import shop


def get_order(order_id):
    o = shop.get_order(order_id)
    if "error" in o:
        return o
    return {"id": o["id"], "status": o["status"],
            "items": [i["title"] for i in o["items"]]}


def send_replacement(order_id):
    o = shop.get_order(order_id)
    if "damaged" not in o.get("note", ""):
        return {"error": f"No damage reported on {order_id}."}
    return {"ok": True, "replacement": "RP-" + o["id"][3:]}


def place_order(customer, title):
    s = shop.check_stock(title)
    if "error" in s:
        return s
    if s["in_stock"] == 0:
        return {"error": f"{s['title']}: no stock "
                         f"until {s['restock']}"}
    return {"ok": True, "order": "BK-2001", "title": s["title"]}


def ask_customer(question):
    return {"ok": True, "asked": question}   # goes in the final reply


TOOLS = {"get_order": get_order, "send_replacement": send_replacement,
         "place_order": place_order, "ask_customer": ask_customer}
