"""Bookshop Helper, Agents #19: human in the loop.

Every tool carries a risk tag. Read-only tools run at once. Before an
irreversible tool (issue_refund) the loop pauses, builds an approval card
from facts in the shop files, and asks a person. A denial goes back to the
model as an error result. The model can also call ask_staff when it is
unsure: a checkpoint where the loop waits for a person's answer.
The person is SIMULATED here: a scripted list of answers stands in for
input(), so the film's runs are repeatable.
Runs against the local stub (stub.py), never a paid API: run.sh sets
ANTHROPIC_BASE_URL to http://127.0.0.1:8819 and a placeholder key.
MODEL: pick a current model ID from the provider's models page.
Keys live in environment variables, never in code.
"""
import json, os, sys, pathlib
from datetime import date
import anthropic

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE / "shared" if (HERE / "shared").exists()
                       else HERE.parent / "shared"))
import shop                                  # real tools, made-up data
from shop import get_order, search_help, _load, TODAY

MODEL = os.environ["MODEL"]      # your model ID
client = anthropic.Anthropic()   # key from env
STAFF_LIMIT_GBP = 20             # help/staff-refund-limits.md
DAMAGE_DAYS = 14                 # help/damaged.md

JO = "C003: The cover of Small Engines was damaged. Refund me."
RUI = "C004: Atlas of Rain arrived soaking wet. Refund please."
SAM = "C001: Refund my order please, I don't want it."


# ---- tools: real functions over the shared shop files ----
def find_orders(customer_id):
    return [{"id": o["id"], "titles": [i["title"] for i in o["items"]]}
            for o in _load("orders.json") if o["customer"] == customer_id]


def issue_refund(order_id, amount_gbp, reason):
    return shop.issue_refund(order_id, amount_gbp)   # the real side effect


TOOLS = {"get_order": get_order, "find_orders": find_orders,
         "search_help": search_help, "issue_refund": issue_refund}

RISK = {"get_order": "read", "find_orders": "read",
        "search_help": "read", "ask_staff": "pause",
        "issue_refund": "irreversible"}


def risk(name):
    return RISK.get(name, "irreversible")   # unknown? treat as risky


def spec(name, desc, **props):
    return {"name": name, "description": desc,
            "input_schema": {"type": "object", "properties": {
                k: {"type": v} for k, v in props.items()},
                "required": list(props)}}


SPECS = [
    spec("get_order", "Look up one order by id, e.g. BK-1001.",
         order_id="string"),
    spec("find_orders", "List a customer's orders by customer id.",
         customer_id="string"),
    spec("search_help", "Search the shop's help pages.", query="string"),
    spec("issue_refund", "Refund money to the customer. Irreversible: "
         "a person must approve it first.", order_id="string",
         amount_gbp="number", reason="string"),
    spec("ask_staff", "Ask a staff member when you are unsure. "
         "The loop waits for their answer.", question="string"),
]


# ---- the approval card: facts from the shop files, not the model ----
def card(name, args):
    o = get_order(args["order_id"])
    if "error" in o:
        return f"APPROVE? {name}: unknown order {args['order_id']}"
    who = next(c["name"] for c in _load("customers.json")
               if c["id"] == o["customer"])
    amt = args["amount_gbp"]
    lines = [f"APPROVE? {name} ({risk(name)})"]
    when = "not delivered"
    if o["delivered"]:
        days = (date.fromisoformat(TODAY)
                - date.fromisoformat(o["delivered"])).days
        when = f"delivered {days} days ago"
    lines.append(f"Order:  {o['id']}, {who}, {when}")
    lines.append(f"Amount: GBP {amt:.2f} (order total GBP {o['total_gbp']:.2f})")
    lines.append(f"Reason: {args['reason']}")
    items = ", ".join(f"{i['title']} {i['price_gbp']:.2f}" for i in o["items"])
    lines.append(f"Items GBP: {items}")
    for i in o["items"]:
        if i["title"].lower() in args["reason"].lower() and amt > i["price_gbp"]:
            lines.append(f"Check:  more than {i['title']} (GBP {i['price_gbp']:.2f})")
    if amt > STAFF_LIMIT_GBP:
        lines.append(f"Check:  over GBP {STAFF_LIMIT_GBP} staff limit")
    if o["delivered"] and days > DAMAGE_DAYS and "damage" in args["reason"].lower():
        lines.append(f"Check:  {DAMAGE_DAYS}-day damage window passed")
    return "\n".join(lines)


# ---- the simulated person: a script stands in for input() ----
SCRIPT = []          # answers, in order, e.g. "yes" or "no: why"
APPROVALS = []       # every decision: (order, amount, decision, why)
CALLS = []           # every tool the model asked for


def person(text):
    """In a real app: return input(text + "\\n> ")."""
    print(text)
    answer = SCRIPT.pop(0)                 # simulated answer
    print("> " + answer)
    return answer


def gate(b):
    """Pause before an irreversible tool; run it only on a yes."""
    answer = person(card(b.name, b.input))
    ok = answer.lower().startswith("yes")
    why = answer.split(":", 1)[1].strip() if ":" in answer else ""
    APPROVALS.append((b.input["order_id"], b.input["amount_gbp"],
                      "approved" if ok else "denied", why))
    if ok:
        return TOOLS[b.name](**b.input)
    return {"error": f"Denied by staff: {why}. Do not repeat this request."}


def run_tool(b, guarded=True):
    CALLS.append(b.name)
    if b.name == "ask_staff":                      # checkpoint
        out = {"answer": person("CHECKPOINT: " + b.input["question"])}
    elif guarded and risk(b.name) != "read":       # pause first
        out = gate(b)
    else:
        out = TOOLS[b.name](**b.input)
    err = isinstance(out, dict) and "error" in out
    return {"type": "tool_result", "tool_use_id": b.id,
            "content": json.dumps(out), "is_error": err}


def agent(task, guarded=True, max_steps=8):
    msgs = [{"role": "user", "content": task}]
    for step in range(max_steps):
        r = client.messages.create(model=MODEL, max_tokens=500,
                                   tools=SPECS, messages=msgs)
        if r.stop_reason != "tool_use":
            return r.content[-1].text
        msgs.append({"role": "assistant", "content": r.content})
        msgs.append({"role": "user", "content": [
            run_tool(b, guarded) for b in r.content
            if b.type == "tool_use"]})
    return "Stopped: step limit reached."
