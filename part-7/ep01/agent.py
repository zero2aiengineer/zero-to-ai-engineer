"""Bookshop Helper, Agents #1: from a RAG bot to a tiny agent loop.

Runs against the local stub (stub.py), never a paid API: run.sh sets
ANTHROPIC_BASE_URL to http://127.0.0.1:8801 and a placeholder key.
MODEL: pick a current model ID from the provider's models page.
Keys live in environment variables, never in code.
"""
import json, os, re, sys, pathlib
import anthropic

sys.path.insert(0, str(pathlib.Path(__file__).parent / "shared"))
from shop import get_order, search_help  # real functions over the shop files

MODEL = os.environ["MODEL"]      # your model ID
client = anthropic.Anthropic()   # key from env


# --- Not an agent (1): one call, with retrieval (the Part 6 RAG bot) ---
def answer(question):
    page = search_help(question, k=1)[0]
    prompt = page["text"] + "\n\n" + question
    r = client.messages.create(
        model=MODEL, max_tokens=300,
        messages=[user(prompt)])
    return r.content[0].text


# --- Not an agent (2): a workflow, a fixed code path ---
def workflow(question):
    oid = re.search(r"BK-\d{4}", question).group()
    order = get_order(oid)
    prompt = f"Order data: {order}\n{question}"
    r = client.messages.create(
        model=MODEL, max_tokens=300,
        messages=[user(prompt)])
    return r.content[0].text


# --- One tool, described to the model ---
TOOLS = [{
    "name": "get_order",
    "description": "Look up one order by its id.",
    "input_schema": {
        "type": "object",
        "properties": {
            "order_id": {"type": "string"}},
        "required": ["order_id"]}}]
FUNCS = {"get_order": get_order}


def user(content):
    return {"role": "user", "content": content}


def assistant(r):
    return {"role": "assistant", "content": r.content}


def ask_model(msgs):
    return client.messages.create(model=MODEL, max_tokens=500,
                                  tools=TOOLS, messages=msgs)


def run_tools(r):
    results = []
    for b in r.content:
        if b.type == "tool_use":
            out = FUNCS[b.name](**b.input)
            print(f"  tool: {b.name}({b.input['order_id']})")
            results.append({"type": "tool_result",
                            "tool_use_id": b.id,
                            "content": json.dumps(out)})
    return results


# --- The agent loop: the model decides the next step; code stops it ---
def run(question, max_steps=5):
    msgs = [user(question)]
    for step in range(1, max_steps + 1):
        r = ask_model(msgs)
        if r.stop_reason != "tool_use":
            return r.content[0].text, step
        msgs.append(assistant(r))
        msgs.append(user(run_tools(r)))
    return "Stopped: step limit", max_steps
