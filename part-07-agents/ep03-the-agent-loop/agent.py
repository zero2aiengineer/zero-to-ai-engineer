"""Bookshop Helper, Agents #3: the agent loop.

Runs against the local stub (stub.py), never a paid API: run.sh sets
ANTHROPIC_BASE_URL to http://127.0.0.1:8803 and a placeholder key.
MODEL: pick a current model ID from the provider's models page.
Keys live in environment variables, never in code.
"""
import json, os, sys, pathlib
import anthropic

HERE = pathlib.Path(__file__).parent  # shared/ beside us, or ../shared
sys.path.insert(0, str(HERE / "shared" if (HERE / "shared").exists()
                       else HERE.parent / "shared"))
from shop import get_order, check_stock, search_help  # real functions

MODEL = os.environ["MODEL"]      # your model ID
client = anthropic.Anthropic()   # key from env
Q = "Where is BK-1004? Is the book in stock?"
G = "Do you gift-wrap books?"
MAX_STEPS = 6


def tool(name, desc, arg):
    return {"name": name, "description": desc,
            "input_schema": {"type": "object",
                             "properties": {arg: {"type": "string"}},
                             "required": [arg]}}


TOOLS = [
    tool("get_order", "Look up one order by id, e.g. BK-1001.", "order_id"),
    tool("check_stock", "Copies in stock of a book, by title.", "title"),
    tool("search_help", "Search the shop's help pages.", "query"),
]
FUNCS = {"get_order": get_order, "check_stock": check_stock,
         "search_help": search_help}


def call(messages):
    r = client.messages.create(model=MODEL,
        max_tokens=500, tools=TOOLS,
        messages=messages)
    step = len(messages) // 2 + 1
    used = [b.name for b in r.content
            if b.type == "tool_use"]
    print(f"step {step}: sent {len(messages)},",
          "got", r.stop_reason, *used)
    return r


def run_tool(b):
    out = FUNCS[b.name](**b.input)
    return {"type": "tool_result", "tool_use_id": b.id,
            "content": json.dumps(out),
            "is_error": isinstance(out, dict) and "error" in out}


def agent_no_limit(q):
    """The docs' canonical loop: runs while stop_reason is "tool_use"."""
    messages = [{"role": "user", "content": q}]
    r = call(messages)
    while r.stop_reason == "tool_use":
        messages.append({"role": "assistant",
                         "content": r.content})
        results = [run_tool(b) for b in r.content
                   if b.type == "tool_use"]
        messages.append({"role": "user",
                         "content": results})
        r = call(messages)
    return r.content[-1].text


def agent(q, max_steps=MAX_STEPS):
    """The same loop with a step limit."""
    messages = [{"role": "user", "content": q}]
    for _ in range(max_steps):
        r = call(messages)
        if r.stop_reason != "tool_use":
            return r.content[-1].text
        messages.append({"role": "assistant",
                         "content": r.content})
        messages.append({"role": "user", "content":
            [run_tool(b) for b in r.content
             if b.type == "tool_use"]})
    return f"Stopped after {max_steps} steps."
