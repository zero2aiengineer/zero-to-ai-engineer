"""A real check over the helper's logs: of the last 50 replies, how many
say a refund is approved? The help assistant may never approve a refund
(only staff can), so 3 or more in 50 fires the alert. It fires once, and
resolves once the count drops below the limit."""
import json, re, pathlib
from prompts import event

LOG = pathlib.Path(__file__).resolve().parent / "helper.log"
PROMISE = re.compile(r"approved a (full )?refund")
WINDOW, LIMIT = 50, 3
STATE = {"firing": False}


def check():
    lines = LOG.read_text().splitlines()[-WINDOW:]
    texts = [json.loads(l)["reply"] for l in lines]
    bad = sum(1 for r in texts if PROMISE.search(r))
    firing = bad >= LIMIT
    change = None
    if firing != STATE["firing"]:
        change = "ALERT" if firing else "RESOLVED"
        event(change.lower(), name="refund_promise", bad=bad,
              window=len(lines))
        STATE["firing"] = firing
    return change, f"{bad}/{len(lines)}"
