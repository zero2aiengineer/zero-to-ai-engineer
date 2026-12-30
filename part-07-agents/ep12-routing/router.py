"""Bookshop Helper, Agents #12: routing.

Classify each message (a forced tool call with an enum), check the answer
in code, then send it to a handler with its own prompt and tools.
Runs against the local stub (stub.py), never a paid API: run.sh sets
ANTHROPIC_BASE_URL to http://127.0.0.1:8812 and a placeholder key.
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
PY = {"get_order": get_order, "check_stock": check_stock,
      "search_help": search_help}


def user(c):
    return {"role": "user", "content": c}


def model(**kw):
    TRACE.append("model")
    return client.messages.create(model=MODEL, max_tokens=300, **kw)


def call(name, **args):
    TRACE.append(name)
    return PY[name](**args)


# ---- 1. classify: one forced tool call, enum of categories ----
CATS = ["order_status", "returns", "stock", "account", "other"]
ROUTE = {"name": "route",
    "description": "Pick the one that fits.",
    "input_schema": {"type": "object",
        "properties": {"category": {
            "type": "string", "enum": CATS}},
        "required": ["category"]}}


def ask_route(msg):
    force = {"type": "tool", "name": "route"}
    return model(tools=[ROUTE], tool_choice=force,
                 messages=[user(msg)])


def classify(msg):
    b = ask_route(msg).content[0]
    if b.type == "tool_use":
        cat = b.input.get("category")
        if cat in CATS:      # check it in code
            return cat
    return "other"           # fallback


# ---- 2. handlers: each route has its own prompt and tools ----
def tool(name, desc, arg):
    return {"name": name, "description": desc,
            "input_schema": {"type": "object",
                             "properties": {arg: {"type": "string"}},
                             "required": [arg]}}


T = {"get_order": tool("get_order", "Look up an order by id, e.g. BK-1001.", "order_id"),
     "check_stock": tool("check_stock", "How many copies of a book are in stock.", "title"),
     "search_help": tool("search_help", "Search the shop's help pages.", "query")}
ALL = list(T.values())           # one helper with every tool

ORDER, STOCK, HELP = T["get_order"], T["check_stock"], T["search_help"]
ROUTES = {
  "order_status": ("You track orders.", [ORDER]),
  "returns": ("You handle returns.", [ORDER, HELP]),
  "stock": ("You check stock.", [STOCK]),
  "account": ("You help with accounts.", [HELP]),
  "other": ("Say a person will reply.", []),
}


def handle(cat, msg, max_steps=4):
    prompt, tools = ROUTES[cat]
    msgs = [user(msg)]
    for _ in range(max_steps):
        kw = {"tools": tools} if tools else {}
        r = model(system=prompt, messages=msgs, **kw)
        if r.stop_reason != "tool_use":
            return r.content[0].text
        msgs.append({"role": "assistant", "content": r.content})
        msgs.append(user([{"type": "tool_result", "tool_use_id": b.id,
                           "content": json.dumps(call(b.name, **b.input))}
                          for b in r.content if b.type == "tool_use"]))
    return "Stopped: step limit reached."


def answer(msg, router=classify):
    TRACE.clear()
    cat = router(msg)
    return cat, handle(cat, msg)


# ---- 3. a cheap baseline: keyword rules, no model call ----
RULES = [
  ("order_status", r"BK-\d+|order|shipped|arrive"),
  ("returns", r"return|refund|send back"),
  ("stock", r"stock|do you have"),
  ("account", r"password|account")]


def rules(msg):
    for cat, pat in RULES:
        if re.search(pat, msg, re.I):
            return cat
    return "other"


# ---- 4. measure: 12 made-up messages, hand-labelled ----
TESTS = [
    ("Where is my order BK-1003?", "order_status"),
    ("My parcel still hasn't come.", "order_status"),
    ("When will BK-1007 arrive?", "order_status"),
    ("Can I send back BK-1001?", "returns"),
    ("The cover was damaged. Refund please.", "returns"),
    ("How do I return an ebook?", "returns"),
    ("Is Maps of the Sea in stock?", "stock"),
    ("Do you have Night Trains?", "stock"),
    ("I can't log in.", "account"),
    ("Please delete my account.", "account"),
    ("Do you sell gift cards?", "other"),
    ("Is there a student discount?", "other"),
]


def accuracy(router):
    hits = [router(m) == want for m, want in TESTS]
    return round(sum(hits) / len(hits), 3)


def misses(router):
    return [(m, router(m)) for m, want in TESTS
            if router(m) != want]
