"""Pantry Chat, episode 8: tool calling.

Runs against the local stub (stub_server.py), never a paid API: run.sh
sets ANTHROPIC_BASE_URL to http://127.0.0.1:18437 and a placeholder key.
MODEL: pick a current model ID from the provider's models page.
Keys live in environment variables, never in code.
"""
import os, anthropic

MODEL = os.environ["MODEL"]     # your model ID
client = anthropic.Anthropic()  # key from env

# The old prompt text from earlier episodes (written last week)
PANTRY = """Pantry:
eggs 12 USD 3.20
milk 2 USD 1.10
rice 1 USD 4.50"""

# The app's live pantry: 3 eggs were used this morning
STOCK = {"eggs": 9, "milk": 2, "rice": 1}


def get_stock(item):
    return STOCK[item]


SCHEMA = {
    "type": "object",
    "properties": {"item": {
        "type": "string",
        "description": "Item name, e.g. eggs"}},
    "required": ["item"],
}

TOOLS = [{
    "name": "get_stock",
    "description": (
        "Look up how many of one item are in "
        "the pantry right now. Use it for any "
        "question about current amounts. Returns "
        "a whole number. Fails if the item is "
        "not in the pantry."),
    "input_schema": SCHEMA,
}]


def ask(prompt):
    """No tools: the model only sees the prompt text."""
    msg = {"role": "user", "content": PANTRY + "\n\n" + prompt}
    r = client.messages.create(model=MODEL, max_tokens=500,
                               messages=[msg])
    return r.content[0].text


def send(msgs):
    return client.messages.create(
        model=MODEL, max_tokens=500,
        tools=TOOLS, messages=msgs)


def run_tool(call):
    res = {"type": "tool_result",
           "tool_use_id": call.id}
    try:
        out = get_stock(**call.input)
        res["content"] = str(out)
    except KeyError as e:
        res["content"] = f"Not in the pantry: {e}"
        res["is_error"] = True
    return res


def chat(question):
    msgs = [{"role": "user", "content": question}]
    for _ in range(5):          # cap the rounds
        r = send(msgs)          # tools=TOOLS
        if r.stop_reason != "tool_use":
            return r.content[0].text
        msgs.append({"role": "assistant",
                     "content": r.content})
        results = [run_tool(b) for b in r.content
                   if b.type == "tool_use"]
        msgs.append({"role": "user",
                     "content": results})
    raise RuntimeError("too many tool rounds")
