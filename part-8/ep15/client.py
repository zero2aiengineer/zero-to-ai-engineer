"""Shopper side: real HTTP requests to the running helper."""
import json, sys, time, urllib.request
sys.path[:0] = ["shared", "../shared"]   # scratch dir or code/ep15
from shop import check_stock
from flags import FILE, bucket, set_flag

URL = "http://127.0.0.1:8150"
CUSTOMERS = ["C001", "C002", "C003", "C004"]


def get(path):
    with urllib.request.urlopen(URL + path) as r:
        return json.loads(r.read())


def recs(cid):
    r = get(f"/recs?c={cid}")
    return r["side"], r["text"]


def side(cid):
    return recs(cid)[0]


def share(ids):
    """Percent of these customers who got the new side."""
    new = sum(side(i) == "new" for i in ids)
    return f"{100 * new / len(ids):.1f}%"


def stub_mode(mode):
    req = urllib.request.Request(
        "http://127.0.0.1:8151/_mode", method="POST",
        data=json.dumps({"mode": mode}).encode(),
        headers={"content-type": "application/json"})
    return json.loads(urllib.request.urlopen(req).read())
