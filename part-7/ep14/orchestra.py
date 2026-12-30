"""Bookshop Helper, Agents #14: orchestrator and workers.

An orchestrator call reads the task and decides the subtasks at run time.
Each worker is a small tool loop with its own short message list and only
the tools its kind of job needs. The orchestrator then synthesises the
workers' findings into one reply.
Runs against the local stub (stub.py), never a paid API: run.sh sets
ANTHROPIC_BASE_URL to http://127.0.0.1:8814 and a placeholder key.
MODEL: pick a current model ID from the provider's models page.
Keys live in environment variables, never in code.
"""
import json, os, sys, pathlib
from datetime import date
from concurrent.futures import ThreadPoolExecutor
from typing import Literal
import anthropic
from pydantic import BaseModel, Field

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "shared"))
from shop import get_order, search_help, _load, TODAY  # real tools

MODEL = os.environ["MODEL"]      # your model ID
client = anthropic.Anthropic()   # key from env
LOG = []                         # (who, characters sent) per model call
TOOLLOG = []                     # (worker, tool, characters of result)


def llm(who, system, messages, tools=None):
    """One model call. Logs who made it and how much text it sent."""
    req = {"system": system, "messages": messages}
    if tools:
        req["tools"] = tools
    LOG.append((who, len(json.dumps(req))))
    return client.messages.create(model=MODEL, max_tokens=600, **req)


def user(text):
    return {"role": "user", "content": text}


# ---- real tools over the shared shop files ----
def customer(cid):
    return next(c for c in _load("customers.json") if c["id"] == cid)


def orders_of(cid):
    return [{"id": o["id"], "status": o["status"]}
            for o in _load("orders.json") if o["customer"] == cid]


def order_facts(order_id):
    o = get_order(order_id)
    if "error" in o:
        return o
    f = {k: o[k] for k in ("id", "status", "placed", "delivered")}
    f["titles"] = [i["title"] for i in o["items"]]
    if o["delivered"]:
        f["days_since_delivery"] = (date.fromisoformat(TODAY)
                                    - date.fromisoformat(o["delivered"])).days
    if "note" in o:
        f["note"] = o["note"]
    return f


def help_search(query):
    return [{"id": p["id"], "text": p["text"]} for p in search_help(query, k=1)]


TOOLS = {"order_facts": order_facts, "help_search": help_search}
SPECS = {
    "order_facts": {"name": "order_facts",
                    "description": "Facts for one order id, with days since delivery.",
                    "input_schema": {"type": "object",
                                     "properties": {"order_id": {"type": "string"}},
                                     "required": ["order_id"]}},
    "help_search": {"name": "help_search",
                    "description": "Search the shop's public help pages.",
                    "input_schema": {"type": "object",
                                     "properties": {"query": {"type": "string"}},
                                     "required": ["query"]}},
}
KIT = {"order": ["order_facts", "help_search"],
       "help": ["help_search"]}


# ---- 1. the orchestrator plans (model) ----
class Sub(BaseModel):
    kind: Literal["order", "help"]
    target: str      # order id or help topic
    job: str


class Plan(BaseModel):
    subtasks: list[Sub] = Field(min_length=1, max_length=5)


PLAN = ("You are the orchestrator. Split the task into subtasks, one per "
        "order or topic that matters. Reply with JSON only: "
        '{"subtasks": [{"kind": "order" or "help", "target": ..., "job": ...}]}')


def plan(task):
    c = customer(task["customer"])
    p = (f"Task: {task['ask']}\nCustomer: {json.dumps(c)}\n"
         f"Orders: {json.dumps(orders_of(c['id']))}\nEmail: {task['email']}")
    r = llm("orchestrator", PLAN, [user(p)])
    pl = Plan.model_validate_json(r.content[0].text)
    mine = {o["id"] for o in orders_of(c["id"])}       # code check:
    pl.subtasks = [s for s in pl.subtasks              # only this
                   if s.kind == "help" or s.target in mine]  # customer's orders
    return pl


# ---- 2. a worker: own messages, own tools, a short loop (model + code) ----
WORK = ("You are a worker. Do only this job, using your tools. "
        "Reply with a short finding of one or two sentences.")


def brief(sub):
    return f"Job: {sub.job}\nTarget: {sub.target}"


def worker(n, sub, max_steps=4):
    msgs = [user(brief(sub))]     # its own list
    tools = [SPECS[t] for t in KIT[sub.kind]]
    for step in range(max_steps):
        r = llm(f"worker {n}", WORK, msgs, tools)
        if r.stop_reason != "tool_use":
            return r.content[0].text
        msgs.append({"role": "assistant", "content": [
            {"type": "tool_use", "id": b.id, "name": b.name, "input": b.input}
            for b in r.content if b.type == "tool_use"]})
        results = []
        for b in r.content:
            if b.type != "tool_use":
                continue
            if b.name in KIT[sub.kind]:
                out = TOOLS[b.name](**b.input)
            else:
                out = {"error": f"{b.name} is not one of your tools"}
            results.append({"type": "tool_result", "tool_use_id": b.id,
                            "content": json.dumps(out)})
            TOOLLOG.append((n, b.name, len(results[-1]["content"])))
        msgs.append({"role": "user", "content": results})
    return "stopped: step limit"


# ---- 3. the orchestrator synthesises (model) ----
SYNTH = ("You are the orchestrator. Write one short reply to the customer "
         "from the workers' findings. Promise nothing the findings do not allow.")


def synthesise(task, pl, found):
    notes = [f"- {s.target}: {f}"
             for s, f in zip(pl.subtasks, found)]
    p = f"Email: {task['email']}\nFindings:\n"
    p += "\n".join(notes)
    r = llm("orchestrator", SYNTH, [user(p)])
    return r.content[0].text


# ---- the whole thing ----
LAST = {}


def run(task):
    LOG.clear(); TOOLLOG.clear()
    pl = plan(task)                   # model plans
    subs = pl.subtasks                # decided now
    ns = range(1, len(subs) + 1)
    with ThreadPoolExecutor() as ex:  # side by side
        found = list(ex.map(worker, ns, subs))
    LAST.update(plan=pl, found=found)
    return synthesise(task, pl, found)  # gathers


def calls():
    return len(LOG)


def sizes():
    """Characters sent, largest call per caller."""
    out = {}
    for who, n in LOG:
        out[who] = max(out.get(who, 0), n)
    return dict(sorted(out.items()))


# ---- for contrast: fixed sectioning (subtasks written in code) ----
SECTIONS = ["order status", "returns policy"]   # same two, every email


ASK = "Review all of this customer's orders and draft one reply."
JO = {"customer": "C003", "ask": ASK,
      "email": "Hi! When will Bread Every Day arrive? The cover of "
               "Small Engines came damaged. And can I use my points?"}
RUI = {"customer": "C004", "ask": ASK,
       "email": "Tracking says delivered. Did both books come?"}
