"""Bookshop Helper, Agents #24: a research agent (mini-project).

Question: which open orders are at risk of a complaint, and what should
staff do? The agent plans, calls read-only tools (orders, stock, help
search), cites the order ids and help page ids it used, works inside a step
and token budget, pauses for a person before its one write tool, and stops
safely when a budget runs out.
A citation guard checks every cited id against what the tools returned.
The person is SIMULATED: a scripted list of answers stands in for input().
Runs against the local stub (stub.py), never a paid API: run.sh sets
ANTHROPIC_BASE_URL to http://127.0.0.1:8824 and a placeholder key.
MODEL: pick a current model ID from the provider's models page.
Keys live in environment variables, never in code.
"""
import json, os, re, sys, pathlib
import anthropic

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE / "shared" if (HERE / "shared").exists()
                       else HERE.parent / "shared"))
from shop import get_order, check_stock, search_help, _load, TODAY

MODEL = os.environ["MODEL"]      # your model ID
client = anthropic.Anthropic()   # key from env

SYSTEM = (f"You are Bookshop Helper's research agent. Today is {TODAY}. "
          "First write a short plan. Use the tools to check facts. Cite "
          "every order as [BK-1003] and every help page as [help:id]. "
          "add_staff_task waits for a person; never assume it ran.")

MAIN = "Which open orders are at risk of a complaint, and what should staff do?"


# ---- read-only tools: real functions over the shared shop files ----
def list_open_orders():
    who = {c["id"]: c["country"] for c in _load("customers.json")}
    return [{"id": o["id"], "status": o["status"], "placed": o["placed"],
             "shipping": o["shipping"], "country": who[o["customer"]],
             "items": [[i["title"], i["qty"]] for i in o["items"]],
             **({"release": o["release"]} if "release" in o else {})}
            for o in _load("orders.json") if o["status"] != "delivered"]


# ---- the one write tool: it changes the staff queue ----
TASKS = []                       # the staff queue (in memory here)


def add_staff_task(order_id, action):
    TASKS.append({"id": f"T-{len(TASKS) + 1}", "order": order_id,
                  "action": action})
    return {"ok": True, "task": TASKS[-1]["id"]}


TOOLS = {"list_open_orders": list_open_orders, "get_order": get_order,
         "check_stock": check_stock, "search_help": search_help,
         "add_staff_task": add_staff_task}
RISK = {"list_open_orders": "read",
        "get_order": "read",
        "check_stock": "read",
        "search_help": "read",
        "add_staff_task": "write"}


def risk(name):
    return RISK.get(name, "write")  # unknown = write


def spec(name, desc, **props):
    return {"name": name, "description": desc,
            "input_schema": {"type": "object", "properties": {
                k: {"type": v} for k, v in props.items()},
                "required": list(props)}}


SPECS = [
    spec("list_open_orders", "List orders not yet delivered: id, status, "
         "placed date, shipping, customer country, items."),
    spec("get_order", "Look up one order by id, e.g. BK-1001.",
         order_id="string"),
    spec("check_stock", "Stock count for a book title.", title="string"),
    spec("search_help", "Search the shop's help pages; returns ids, "
         "titles and text.", query="string"),
    spec("add_staff_task", "Add a task to the staff queue. A person must "
         "approve it first.", order_id="string", action="string"),
]


# ---- what the tools returned: the only ids the answer may cite ----
def ids_in(name, out):
    if isinstance(out, dict) and "error" in out:
        return set()
    if name == "search_help":
        return {"help:" + p["id"] for p in out}
    if name == "list_open_orders":
        return {o["id"] for o in out}
    if name == "get_order":
        return {out["id"]}
    return set()


CITE = re.compile(r"\[(BK-\d{4}|help:[a-z0-9-]+)\]")


def cited(text):
    return set(CITE.findall(text))


# ---- the person, simulated: a script stands in for input() ----
SCRIPT = []                      # answers in order: "yes" or "no: why"
APPROVED = []                    # (tool, args) a person said yes to


def person(text):
    """In a real app: return input(text + "\\n> ")."""
    print(text)
    answer = SCRIPT.pop(0)
    print("> " + answer)
    return answer


def gate(b):
    card = (f"APPROVE? {b.name} ({risk(b.name)})\n"
            f"Order:  {b.input.get('order_id')}\n"
            f"Action: {b.input.get('action')}")
    answer = person(card)
    if answer.lower().startswith("yes"):
        APPROVED.append((b.name, dict(b.input)))
        return TOOLS[b.name](**b.input)
    why = answer.split(":", 1)[-1].strip()
    return {"error": f"Staff said no: {why}. Do not retry."}


def run_tool(b, run):
    run["calls"].append(b.name)
    if risk(b.name) == "read":
        out = TOOLS[b.name](**b.input)
    else:
        out = gate(b)        # pause for a person
    run["seen"] |= ids_in(b.name, out)
    err = isinstance(out, dict) and "error" in out
    return {"type": "tool_result", "tool_use_id": b.id,
            "content": json.dumps(out), "is_error": err}


def agent(question, max_steps=8, max_tokens=12000):
    run = {"q": question, "plan": None, "calls": [], "seen": set(),
           "steps": 0, "tokens": 0, "answer": None, "stopped": None,
           "tasks_before": len(TASKS)}
    msgs = [{"role": "user", "content": question}]
    while True:
        if run["steps"] >= max_steps:
            return stop(run, f"step budget ({max_steps})")
        if run["tokens"] >= max_tokens:
            return stop(run, f"token budget ({max_tokens})")
        r = client.messages.create(model=MODEL, max_tokens=800,
                                   system=SYSTEM, tools=SPECS,
                                   messages=msgs)
        run["steps"] += 1
        u = r.usage
        run["tokens"] += u.input_tokens + u.output_tokens
        msgs.append({"role": "assistant", "content": r.content})
        text = " ".join(b.text for b in r.content if b.type == "text")
        if run["plan"] is None and text.startswith("Plan:"):
            run["plan"] = text
        if r.stop_reason == "tool_use":
            msgs.append({"role": "user", "content": [
                run_tool(b, run) for b in r.content
                if b.type == "tool_use"]})
            continue
        bad = cited(text) - run["seen"]
        if bad:                          # citation guard
            run["calls"].append("guard")
            msgs.append({"role": "user", "content":
                         f"Not retrieved: {sorted(bad)}. "
                         "Cite only ids your tools returned."})
            continue
        run["answer"] = text
        return run


def stop(run, why):
    wrote = len(TASKS) - run["tasks_before"]
    run["stopped"] = why
    run["answer"] = (f"Stopped safely: {why} reached.\n"
                     f"Tasks written: {wrote}. "
                     f"Ids retrieved so far: {len(run['seen'])}.")
    return run
