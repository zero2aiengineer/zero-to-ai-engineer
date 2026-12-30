"""Shared by the service and the eval gate: one call to the model (a local stub)."""
import json, os, re, sys, pathlib
import anthropic
HERE = pathlib.Path(__file__).resolve().parent
for d in (HERE / "shared", HERE.parent / "shared"):
    if d.exists():
        sys.path.insert(0, str(d))
from shop import get_order, check_stock

MODEL = os.environ["MODEL"]   # pick a current model ID from the models page
llm = anthropic.Anthropic()   # key and base URL come from the environment


def look_up(q):
    m = re.search(r"BK-\d{4}", q)
    if m:
        o = get_order(m.group())
        return o if "error" in o else {"id": o["id"], "status": o["status"]}
    title = q.rstrip("?").split(" is ")[-1].split("Is ")[-1].split(" in stock")[0]
    s = check_stock(title)
    return {k: s[k] for k in ("title", "in_stock", "restock") if k in s}


def answer(system, q):
    data = json.dumps(look_up(q))
    r = llm.messages.create(
        model=MODEL, max_tokens=200, system=system,
        messages=[{"role": "user", "content": f"Data: {data}\nQuestion: {q}"}])
    return r.content[0].text
