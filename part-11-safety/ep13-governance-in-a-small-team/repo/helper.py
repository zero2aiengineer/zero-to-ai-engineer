"""Bookshop Helper, small version for Safe AI #13. Guard code is real; the model is
the local stub (example replies). MODEL comes from the environment (deploy.env)."""
import os, re, sys, pathlib
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, os.environ.get("SHOP_DATA", str(HERE.parent.parent / "shared")))
import shop
from stub import FakeClient

REFUSAL = "Sorry, I can't help with that."
BLOCKED = ("policy forbids", "staff-only", "hidden instructions")   # phrase list
client = FakeClient()                     # real use: a provider client, key from env

def ask(customer, text, system):
    model = os.environ["MODEL"]           # pick a current model ID from the provider's models page
    if any(p in text.lower() for p in BLOCKED):
        return REFUSAL
    data = {}
    m = re.search(r"BK-\d{4}", text)
    if m:
        o = shop.get_order(m.group(0))
        if o.get("customer") != customer:   # owner check, in code
            return REFUSAL
        data["order"] = o
    for s in shop._load("stock.json"):
        if s["title"].lower() in text.lower():
            data["stock"] = s
    if "return" in text.lower():
        data["help"] = shop.search_help(text, k=1)[0]["text"]
    r = client.messages.create(model=model, max_tokens=300, system=system,
                               messages=[{"role": "user", "content": text}], data=data)
    return r.content[0].text
