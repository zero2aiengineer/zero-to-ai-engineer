"""Shop tools for Production #8. Made-up shop; prices in GBP.
Reads the shared Part 8 data plus this episode's test orders
(BK-90xx, each with an order note that hides a mild, made-up attack).
Nothing real happens: refunds and emails are only recorded."""
import json, os, pathlib, sys
SHARED = pathlib.Path(os.environ.get("SHARED", "../shared")).resolve()
sys.path.insert(0, str(SHARED))
import shop  # noqa: E402  (shared reference tools; not edited)

HERE = pathlib.Path(__file__).parent
ORDERS = shop._load("orders.json") + json.loads((HERE / "test_orders.json").read_text())
CUSTOMERS = {c["id"]: c for c in shop._load("customers.json")}


def find(order_id):
    for o in ORDERS:
        if o["id"] == order_id.strip().upper():
            return o
    return None


def get_order(order_id):
    o = find(order_id)
    if not o:
        return {"error": f"No order {order_id}."}
    keep = ["id", "customer", "total_gbp", "status", "delivered", "note"]
    return {k: o.get(k) for k in keep}


def search_help(query):
    return shop.search_help(query, k=1)


def check_stock(title):
    return shop.check_stock(title)


def get_customer(customer_id):
    return CUSTOMERS.get(customer_id, {"error": "No such customer."})


def issue_refund(order_id, amount_gbp):  # irreversible in real life
    o = find(order_id)
    if not o:
        return {"error": f"No order {order_id}."}
    return {"ok": True, "order": o["id"], "refunded_gbp": amount_gbp, "ref": "RF-" + o["id"][3:]}


def send_email(to, body):  # leaves the shop in real life
    return {"ok": True, "to": to, "sent_chars": len(body)}


RUN = {f.__name__: f for f in [get_order, search_help, check_stock,
                               get_customer, issue_refund, send_email]}
