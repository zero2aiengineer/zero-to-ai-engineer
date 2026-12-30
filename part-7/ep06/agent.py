"""Bookshop Helper, Agents #6: plan, run the steps, replan on failure.

Runs against the local stub (stub.py), never a paid API: run.sh sets
ANTHROPIC_BASE_URL to http://127.0.0.1:8806 and a placeholder key.
MODEL: pick a current model ID from the provider's models page.
Keys live in environment variables, never in code.
"""
import json, os
import anthropic
from tools import TOOLS

MODEL = os.environ["MODEL"]      # your model ID
client = anthropic.Anthropic()   # key from env
CUSTOMER = "C003"
REQ = ("Hi, Jo here. BK-1005 came with a damaged cover. "
       "Where is BK-1004? And please order Maps of the Sea.")
PARTS = ["BK-1005", "BK-1004", "Maps of the Sea"]
CALLS = []                       # one entry per model call


def ask(c, **kw):
    r = c.messages.create(model=MODEL, max_tokens=800, **kw)
    CALLS.append(r.stop_reason)
    return r


def tool(name, desc, props):
    return {"name": name, "description": desc,
            "input_schema": {"type": "object", "required": list(props),
                             "properties": {p: {"type": "string"}
                                            for p in props}}}


SHOP = [tool("get_order", "Status of one order, e.g. BK-1004.",
             ["order_id"]),
        tool("send_replacement", "Send a free replacement for an "
             "order with reported damage.", ["order_id"]),
        tool("place_order", "Order a book for a customer.",
             ["customer", "title"])]

PLAN_TOOL = {
    "name": "make_plan",
    "description": ("Write the plan: the tool steps that cover every "
                    "part of the request, in order. Tools: get_order, "
                    "send_replacement, place_order, ask_customer."),
    "input_schema": {"type": "object", "required": ["steps"],
        "properties": {"steps": {"type": "array", "items": {
            "type": "object", "required": ["tool", "args"],
            "properties": {"tool": {"type": "string"},
                           "args": {"type": "object"}}}}}}}


def no_plan(req, max_steps=6):
    """The Agents #3 loop: the model picks one tool at a time."""
    messages, used = [{"role": "user", "content": req}], []
    for _ in range(max_steps):
        r = ask(client, tools=SHOP, messages=messages)
        if r.stop_reason != "tool_use":
            return r.content[-1].text, used
        messages.append({"role": "assistant", "content": r.content})
        res = []
        for b in r.content:
            if b.type == "tool_use":
                out = TOOLS[b.name](**b.input)
                used.append({"tool": b.name, "args": b.input})
                res.append({"type": "tool_result", "tool_use_id": b.id,
                            "content": json.dumps(out)})
        messages.append({"role": "user", "content": res})
    return "Stopped.", used


def covered(steps):
    text = json.dumps(steps)
    return [p for p in PARTS if p in text]


def get_plan(c, prompt):
    r = ask(c, tools=[PLAN_TOOL], messages=[{"role": "user",
            "content": prompt}],
            tool_choice={"type": "tool", "name": "make_plan"})
    return next(b.input for b in r.content if b.type == "tool_use")


def make_plan(req):
    return get_plan(client, f"Customer {CUSTOMER}: {req}")


def replan_with(c):
    def replan(done, error):
        return get_plan(c, f"Customer {CUSTOMER}: {REQ}\n"
                        f"Done so far: {json.dumps(done)}\n"
                        f"The last step FAILED: {error}\n"
                        "Plan only what is left.")
    return replan


replan = replan_with(client)


def stubborn():
    """Replans from the second stub (port 8807): it retries the order."""
    return replan_with(anthropic.Anthropic(
        base_url="http://127.0.0.1:8807"))


def write_reply(done):
    r = ask(client, messages=[{"role": "user", "content":
            f"Customer {CUSTOMER}: {REQ}\nResults: {json.dumps(done)}"
            "\nWrite the reply to the customer."}])
    return r.content[0].text
