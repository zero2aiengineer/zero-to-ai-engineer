"""Shopper side: real HTTP requests to the running helper, plus the checks."""
import json, random, sys, time, urllib.request, pathlib
HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
from alert import check
from prompts import set_alias, current

URL = "http://127.0.0.1:8210"
KINDS = ["ebook", "late", "where", "stock", "post"]
rng = random.Random(21)   # made-up traffic, fixed seed


def ask(cid, kind):
    req = urllib.request.Request(
        URL + "/ask", method="POST",
        data=json.dumps({"cid": cid, "kind": kind}).encode(),
        headers={"content-type": "application/json"})
    return json.loads(urllib.request.urlopen(req).read())


def traffic(n, stop_on_alert=False):
    """n made-up requests, one every 100 ms; the check runs every 20."""
    for i in range(1, n + 1):
        cid = f"U{rng.randint(1, 150):03d}"
        kind = rng.choices(KINDS, weights=[1, 1, 3, 2, 3])[0]
        ask(cid, kind)
        time.sleep(0.1)
        if i % 20 == 0:
            change, seen = check()
            if change:
                print(f"{change} refund_promise {seen} at request {i}")
                if stop_on_alert and change == "ALERT":
                    return
    print("last check", check()[1])
