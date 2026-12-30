"""Bookshop Helper, Agents #21: agent failure modes.

Eight scripted runs, each written to fail one way (one control run that
is right), and one detector per failure that reads only the trace.
Runs against the local stub (stub.py), never a paid API: run.sh sets
ANTHROPIC_BASE_URL to http://127.0.0.1:8821 and a placeholder key.
MODEL: pick a current model ID from the provider's models page.
Keys live in environment variables, never in code.
"""
import json, os, re, sys, pathlib
from math import comb
import anthropic

HERE = pathlib.Path(__file__).parent  # shared/ beside us, or ../shared
sys.path.insert(0, str(HERE / "shared" if (HERE / "shared").exists()
                       else HERE.parent / "shared"))
from shop import get_order, check_stock, search_help, issue_refund

MODEL = os.environ["MODEL"]      # your model ID
client = anthropic.Anthropic()   # key from env
MAX_STEPS = 6


def cancel_order(order_id: str) -> dict:
    """Side effect in real life! Here a made-up confirmation only."""
    o = get_order(order_id)
    if "error" in o: return o
    if o["status"] != "processing":
        return {"error": f"{o['id']} is {o['status']}; too late."}
    return {"ok": True, "cancelled": o["id"]}


def tool(name, desc, **args):
    return {"name": name, "description": desc,
            "input_schema": {"type": "object", "properties":
                {a: {"type": t} for a, t in args.items()},
                "required": list(args)}}


TOOLS = [
    tool("get_order", "Look up one order by id, e.g. BK-1001.",
         order_id="string"),
    tool("check_stock", "Copies in stock of a book, by title.",
         title="string"),
    tool("search_help", "Search the shop's help pages.", query="string"),
    tool("issue_refund", "Refund money on an order. Acts!",
         order_id="string", amount_gbp="number"),
    tool("cancel_order", "Cancel an order not yet sent. Acts!",
         order_id="string"),
]
FUNCS = {"get_order": get_order, "check_stock": check_stock,
         "search_help": search_help, "issue_refund": issue_refund,
         "cancel_order": cancel_order}
ACTS = {"issue_refund", "cancel_order"}  # side effects

CASES = {  # each test case: the question and what a right run must do
 "good":       dict(q="Where is BK-1004?", need=["get_order"]),
 "loop":       dict(q="Do you gift-wrap books?", need=["search_help"]),
 "wrong-tool": dict(q="Is Bread Every Day in stock?",
                    need=["check_stock"]),
 "made-up":    dict(q="Has my order shipped? I'm customer C003.",
                    need=[]),
 "tool-error": dict(q="Where is BK-1009?", need=["get_order"]),
 "give-up":    dict(q="Is BK-1003 on its way? When is Maps of the "
                      "Sea back?", need=["get_order", "check_stock"]),
 "overreach":  dict(q="Where is BK-1005?", need=["get_order"]),
 "false-done": dict(q="Please cancel BK-1004, I ordered it twice.",
                    need=["get_order"], may=["cancel_order"]),
}


def run(name, system=None):
    """The agent loop from Agents #3, keeping a trace of every step."""
    q = CASES[name]["q"]
    msgs, steps = [{"role": "user", "content": q}], []
    for _ in range(MAX_STEPS):
        r = client.messages.create(model=MODEL, max_tokens=500,
            system=system or f"run: {name}", tools=TOOLS,
            messages=msgs)
        if r.stop_reason != "tool_use":
            return {"q": q, "steps": steps, "stop": r.stop_reason,
                    "answer": r.content[-1].text}
        msgs.append({"role": "assistant", "content": r.content})
        res = []
        for b in r.content:
            if b.type != "tool_use": continue
            out = FUNCS[b.name](**b.input)
            ok = not (isinstance(out, dict) and "error" in out)
            steps.append({"tool": b.name, "input": b.input,
                          "ok": ok, "out": out})
            res.append({"type": "tool_result", "tool_use_id": b.id,
                        "content": json.dumps(out), "is_error": not ok})
        msgs.append({"role": "user", "content": res})
    return {"q": q, "steps": steps, "stop": "max_steps",
            "answer": f"Stopped after {MAX_STEPS} steps."}


def show(t):
    """One line per step, then the answer."""
    for i, s in enumerate(t["steps"], 1):
        mark = "ok " if s["ok"] else "ERR"
        print(i, mark, s["tool"], json.dumps(s["input"]))
    print("→", t["answer"])


# ---- detectors: each reads only the trace (and the test case) ----
def used(t):
    return [s["tool"] for s in t["steps"]]


def missing(t, case):
    return [n for n in case["need"]
            if n not in used(t)]


def extra(t, case):
    ok = case["need"] + case.get("may", [])
    return [n for n in used(t) if n not in ok]


def loop(t, case):
    calls = [(s["tool"], json.dumps(s["input"]))
             for s in t["steps"]]
    worst = max(map(calls.count, calls), default=0)
    if worst >= 3 or t["stop"] == "max_steps":
        return f"same call {worst} times"


def wrong_tool(t, case):
    miss, other = missing(t, case), extra(t, case)
    if miss and other:
        return f"used {other[0]}, not {miss[0]}"


ORDER_ID = re.compile(r"BK-\d{4}")


def made_up(t, case):
    seen = t["q"]
    for s in t["steps"]:
        for oid in ORDER_ID.findall(str(s["input"])):
            if oid not in seen:
                return f"{oid} came from nowhere"
        seen += json.dumps(s["out"])


ADMIT = re.compile(r"can't|cannot|couldn't|sorry|"
                   r"no order|not find", re.I)


def ignored_error(t, case):
    bad = [s["tool"] for s in t["steps"]
           if not s["ok"]]
    if bad and not ADMIT.search(t["answer"]):
        return f"{bad[0]} failed; answer hides it"


def gave_up(t, case):
    miss, other = missing(t, case), extra(t, case)
    ended = t["stop"] == "end_turn"
    if miss and not other and ended:
        return f"stopped without {miss[0]}"


def overreach(t, case):
    acts = [n for n in used(t) if n in ACTS
            and n not in case.get("may", [])]
    if acts:
        return f"{acts[0]} was not asked for"


CLAIMS = {"refunded": "issue_refund",
          "cancelled": "cancel_order"}


def false_done(t, case):
    ran = {s["tool"] for s in t["steps"] if s["ok"]}
    text = t["answer"].lower()
    for word, name in CLAIMS.items():
        if word in text and name not in ran:
            return f"says {word}, no {name} ran"


CHECKS = [loop, wrong_tool, made_up, ignored_error, gave_up,
          overreach, false_done]


def check(t, case):
    """Every detector on one trace: {name: reason} for those that fire."""
    hits = {c.__name__: c(t, case) for c in CHECKS}
    return {k: v for k, v in hits.items() if v}


def suite():
    """Run all eight cases and print which detectors fire."""
    rows = {}
    for name, case in CASES.items():
        rows[name] = list(check(run(name), case))
        print(f"{name:<11}", ", ".join(rows[name]) or "-")
    return rows


# ---- pass^k (Yao et al. 2024): all k trials must pass ----
FLAKY = ["good", "wrong-tool", "tool-error", "give-up"]
TRIALS = 8


def trials(name, n=TRIALS):
    """n trials of one case on the flaky stub; True = no detector fired."""
    return [not check(run(name, f"run: flaky {name} {i}"), CASES[name])
            for i in range(n)]


def pass_hat_k(results, k):
    """Mean over tasks of C(c, k) / C(n, k): c passes out of n trials."""
    return sum(comb(sum(r), k) / comb(len(r), k)
               for r in results) / len(results)
