"""Bookshop Helper, Agents #16: one agent versus a lead agent with
subagents. Runs against the local stub (stub.py), never a paid API:
run.sh sets ANTHROPIC_BASE_URL to http://127.0.0.1:8816 and a
placeholder key. MODEL: pick a current model ID from the provider's
models page. Keys live in environment variables, never in code.
Token counts are estimates from a small local tokenizer (tokens.py).
"""
import json, os, sys, time, pathlib
from concurrent.futures import ThreadPoolExecutor
import anthropic

HERE = pathlib.Path(__file__).parent
sys.path[:0] = [str(HERE), str(HERE.parent / "shared")]
from shop import get_order, check_stock, search_help, _load  # real
from tokens import count                                     # estimate

MODEL = os.environ["MODEL"]      # your model ID
client = anthropic.Anthropic()   # key from env
TOOL_WAIT = 0.2                  # made-up tool latency, seconds
TASK = ("Christmas Eve check: which open orders are at risk, "
        "and what do we tell each customer?")


def list_open_orders():
    return {"open": [{"id": o["id"], "status": o["status"],
                      "shipping": o["shipping"]}
                     for o in _load("orders.json")
                     if o["status"] != "delivered"]}


def tool(name, desc, arg=None):
    props = {arg: {"type": "string"}} if arg else {}
    return {"name": name, "description": desc,
            "input_schema": {"type": "object", "properties": props,
                             "required": [arg] if arg else []}}


TOOLS = [
    tool("list_open_orders", "Ids of orders not yet delivered."),
    tool("get_order", "Look up one order by id, e.g. BK-1001.", "order_id"),
    tool("check_stock", "Copies in stock of a book, by title.", "title"),
    tool("search_help", "Search the shop's help pages.", "query"),
]
DELEGATE = tool("delegate",
    "Hand one task to a new subagent.", "brief")
FUNCS = {"list_open_orders": list_open_orders, "get_order": get_order,
         "check_stock": check_stock, "search_help": search_help}

ONE = ("You are Bookshop Helper, working for a small UK bookshop. "
       "Use the tools to check facts. Never guess an order's status. "
       "Answer staff in short, plain sentences.")
SUB = ("You are a subagent of Bookshop Helper. Do only the task in "
       "your brief, using the tools. Reply with one line.")
LEAD_VAGUE = ("You are the lead agent of Bookshop Helper. Split the "
              "task and delegate the parts to subagents.")
LEAD = LEAD_VAGUE + (
    " Give one order per subagent. Each brief"
    " needs an objective, an output format, the"
    " tools to use and clear boundaries."
    " Combine the subagents' summaries.")

LEDGER = {}    # context name -> [input tokens, output tokens] (estimate)
SIZES = {}     # context name -> input size of each call (estimate)
TRACE = []     # (context, tool, input)


def call(ctx, system, messages, tools):
    sent = count(json.dumps([system, tools, messages]))
    r = client.messages.create(model=MODEL, max_tokens=1024,
        system=system, messages=messages, tools=tools)
    blocks = [b.model_dump(exclude_none=True) for b in r.content]
    got = count(json.dumps(blocks))
    i, o = LEDGER.get(ctx, [0, 0])
    LEDGER[ctx] = [i + sent, o + got]
    SIZES.setdefault(ctx, []).append(sent)
    return r, blocks


def run_tool(ctx, b):
    TRACE.append((ctx, b["name"], *b["input"].values()))
    time.sleep(TOOL_WAIT)
    out = FUNCS[b["name"]](**b["input"])
    return {"type": "tool_result", "tool_use_id": b["id"],
            "content": json.dumps(out)}


def loop(ctx, system, task, tools=TOOLS, run=run_tool):
    """The tool loop from Agents #3. One messages list = one context."""
    messages = [{"role": "user", "content": task}]
    while True:
        r, blocks = call(ctx, system, messages, tools)
        if r.stop_reason != "tool_use":
            return r.content[0].text
        messages.append({"role": "assistant", "content": blocks})
        uses = [b for b in blocks if b["type"] == "tool_use"]
        messages.append({"role": "user",
                         "content": run(ctx, uses)})


def tools_in_turn(ctx, uses):
    return [run_tool(ctx, b) for b in uses]


def one_agent(task=TASK):
    return loop("one agent", ONE, task, run=tools_in_turn)


def subagent(n, brief):
    """A fresh context: its own messages list."""
    return loop(f"sub {n}", SUB, brief,
                run=tools_in_turn)


def lead_agent(task=TASK, system=LEAD, workers=5):
    def run(ctx, uses):
        jobs = [b for b in uses if b["name"] == "delegate"]
        out = tools_in_turn(ctx, [b for b in uses if b not in jobs])
        with ThreadPoolExecutor(max_workers=workers) as pool:
            done = pool.map(lambda nb: subagent(nb[0], nb[1]["input"]["brief"]),
                            enumerate(jobs, 1))
            for b, summary in zip(jobs, done):
                TRACE.append((ctx, "delegate", b["input"]["brief"]))
                out.append({"type": "tool_result", "tool_use_id": b["id"],
                            "content": json.dumps({"summary": summary})})
        return out
    return loop("lead", system, task,
                tools=TOOLS[:1] + [DELEGATE],
                run=run)


def reset():
    LEDGER.clear(); SIZES.clear(); TRACE.clear()


def timed(f, *a, **k):
    t0 = time.perf_counter()
    out = f(*a, **k)
    return out, round(time.perf_counter() - t0, 1)


def total(ledger=None):
    return sum(i + o for i, o in (ledger or LEDGER).values())


def checked():
    """How many times each open order was looked up (from TRACE)."""
    open_ids = list_open_orders()["open"]
    ids = [o["id"] for o in open_ids]
    got = [t[2] for t in TRACE
           if t[1] == "get_order"]
    return {i: got.count(i) for i in ids}


def report():
    """One line per context: model calls, tokens in + out, biggest input."""
    for ctx in sorted(LEDGER, key=lambda c: (c[:3] == "sub", c)):
        n, big = len(SIZES[ctx]), max(SIZES[ctx])
        print(f"{ctx:<9} calls {n}  tokens {sum(LEDGER[ctx]):>5}"
              f"  biggest {big:>4}")


def briefs():
    return [t[2] for t in TRACE if t[1] == "delegate"]


IN_USD, OUT_USD = 1.80, 9.00     # made-up prices per million tokens


def cost(runs=1000):
    i = sum(v[0] for v in LEDGER.values())
    o = sum(v[1] for v in LEDGER.values())
    return round((i * IN_USD + o * OUT_USD) / 1e6 * runs, 2)
