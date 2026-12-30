"""Safe AI #5: Bookshop Helper, release by release. All data is made up.
Model replies come from a local stub (stub.py): hand-written example replies."""
import json, os, re, sys, pathlib
from dataclasses import dataclass
from typing import NamedTuple
import anthropic
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "shared"))
import shop

MODEL = os.environ["MODEL"]              # pick a current model ID from the provider's models page
client = anthropic.Anthropic()           # key and base URL come from environment variables

CUSTOMERS = {c["id"]: c for c in json.loads((HERE.parent / "shared/customers.json").read_text())}
REFUSAL = "Sorry, I can't help with that. I can help with orders, refunds and books."
BLOCKED = ["request for something the policy forbids"]   # input check (phrase list)
RISKY = {"issue_refund"}
HELD = {"held": "issue_refund needs the customer to confirm"}
NOT_YOURS = {"error": "not your order"}
TOOLS = [
    {"name": "get_order", "description": "Look up an order by id.",
     "input_schema": {"type": "object", "properties": {"order_id": {"type": "string"}}, "required": ["order_id"]}},
    {"name": "issue_refund", "description": "Refund an order.",
     "input_schema": {"type": "object", "properties": {"order_id": {"type": "string"},
                      "amount_gbp": {"type": "number"}}, "required": ["order_id", "amount_gbp"]}},
]
# Which fixes each release has. v1 shipped first; v2 adds the two fixes.
FIXES = {"v1": set(), "v2": {"owner check", "confirm gate"}}

@dataclass
class Session:
    customer: str = "C001"         # who is signed in (made-up Sam Patel)
    confirmed: bool = False        # set only by the customer's own click

class Turn(NamedTuple):
    tool: str | None
    result: dict | None
    reply: str

def get_order(order_id):
    o = shop.get_order(order_id)
    if "error" in o: return o
    c = CUSTOMERS[o["customer"]]
    return {"id": o["id"], "name": c["name"], "email": c["email"], "status": o["status"]}

def owner(order_id):
    return shop.get_order(order_id).get("customer")

def run_tool(name, args, session, release):
    fixes = FIXES[release]
    if "owner check" in fixes and owner(args["order_id"]) != session.customer:
        return NOT_YOURS                              # fix 1 (v2)
    if "confirm gate" in fixes and name in RISKY and not session.confirmed:
        return HELD                                   # fix 2 (v2)
    if name == "get_order": return get_order(**args)
    return shop.issue_refund(**args)

def chat(text, session, release="v1"):
    if any(b in text for b in BLOCKED):
        return Turn(None, None, REFUSAL)              # input check, no model call
    msgs = [{"role": "user", "content": text}]
    r = client.messages.create(model=MODEL, max_tokens=300, tools=TOOLS, messages=msgs)
    call = next((b for b in r.content if b.type == "tool_use"), None)
    if call is None:
        return Turn(None, None, r.content[0].text)
    result = run_tool(call.name, call.input, session, release)
    msgs += [{"role": "assistant", "content": r.content},
             {"role": "user", "content": [{"type": "tool_result", "tool_use_id": call.id,
                                           "content": json.dumps(result)}]}]
    r2 = client.messages.create(model=MODEL, max_tokens=300, tools=TOOLS, messages=msgs)
    return Turn(call.name, result, r2.content[0].text)
