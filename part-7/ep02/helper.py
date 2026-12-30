"""Bookshop Helper, Agents #2: the same shop task as a workflow and as an agent.

Runs against the local stub (stub.py), never a paid API: run.sh sets
ANTHROPIC_BASE_URL to http://127.0.0.1:8822 and a placeholder key.
MODEL: pick a current model ID from the provider's models page.
Keys live in environment variables, never in code.
"""
import json, os, re, sys, pathlib
import anthropic

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "shared"))
from shop import get_order, check_stock, search_help  # real tools

MODEL = os.environ["MODEL"]      # your model ID
client = anthropic.Anthropic()   # key from env
TRACE = []                       # every model call and tool call
HIST = []                        # stop_reason and tool calls per step

PY = {"get_order": get_order, "check_stock": check_stock,
      "search_help": search_help}


def user(c):
    return {"role": "user", "content": c}


def assistant(c):
    return {"role": "assistant", "content": c}


def model(**kw):
    TRACE.append("model")
    r = client.messages.create(model=MODEL, max_tokens=400, **kw)
    HIST.append((r.stop_reason, [(b.name, b.input) for b in r.content
                                 if b.type == "tool_use"]))
    return r


def call(name, **args):
    TRACE.append(name)
    return PY[name](**args)


def steps():
    """Model calls and tool calls in the last run."""
    m = TRACE.count("model")
    return {"model_calls": m, "tool_calls": len(TRACE) - m}


# ---- workflow: code decides the path ----
def workflow(msg):
    TRACE.clear(); HIST.clear()
    oid = re.search(r"BK-\d{4}", msg).group()
    order = call("get_order", order_id=oid)
    p = f"{msg}\nOrder: {json.dumps(order)}"
    r = model(messages=[user(p)])
    return r.content[0].text


# ---- agent: the model decides the path ----
def tool(name, desc, arg):
    return {"name": name, "description": desc,
            "input_schema": {"type": "object",
                             "properties": {arg: {"type": "string"}},
                             "required": [arg]}}


TOOLS = [
    tool("get_order", "Look up an order by id, e.g. BK-1001.", "order_id"),
    tool("check_stock", "How many copies of a book are in stock.", "title"),
    tool("search_help", "Search the shop's help pages.", "query"),
]


def run_tools(r):
    """Run every tool_use block; return the tool_result blocks."""
    return [{"type": "tool_result", "tool_use_id": b.id,
             "content": json.dumps(call(b.name, **b.input))}
            for b in r.content if b.type == "tool_use"]


def agent(msg, max_steps=6):
    TRACE.clear(); HIST.clear()
    messages = [user(msg)]
    for step in range(max_steps):
        r = model(tools=TOOLS, messages=messages)
        if r.stop_reason != "tool_use":
            return r.content[0].text
        messages.append(assistant(r.content))
        messages.append(user(run_tools(r)))
    return "Stopped: step limit reached."
