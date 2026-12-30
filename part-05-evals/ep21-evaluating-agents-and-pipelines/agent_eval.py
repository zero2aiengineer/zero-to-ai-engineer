# Scores eight saved EXAMPLE traces of a Bookshop Helper agent:
# outcome, tool calls, steps, first failing step, pass^k.
# All scoring runs for real; no model is called.
import json
from collections import Counter
from math import comb

data = json.load(open("traces_ep21.json"))
TASK, SHOP, RUNS = data["task"], data["shop"], data["runs"]
TOOLS = {"look_up_order", "check_policy", "start_return"}
REF = TASK["required"] + ["reply"]    # the expected path


def final_state(run):                 # replay actions in a fake shop
    return [[s["args"]["order_id"], s["args"]["item"]]
            for s in run["steps"]
            if s.get("tool") == "start_return"]


def reply(run):                       # the last step is the reply
    return run["steps"][-1].get("reply", "")


def outcome(run):                     # did the world end up right?
    done = final_state(run) == TASK["goal"]
    said = TASK["must_include"] in reply(run)
    return done and said


def tool_ok(s):                       # right tool, valid arguments?
    a = s["args"]
    if s["tool"] not in TOOLS:
        return False
    if s["tool"] == "check_policy":
        return a["topic"] == "returns"
    order = SHOP.get(a["order_id"], {})
    if s["tool"] == "look_up_order":
        return bool(order)
    item = order.get(a["item"], {})
    return item.get("returnable", False)


def tools_ok(run):
    return all(tool_ok(s) for s in run["steps"][:-1])


def steps_ok(run):                    # expected tools, in order
    steps = run["steps"][:-1]         # all but the reply
    used = [s["tool"] for s in steps]
    return used == TASK["required"]


def step_ok(s):
    if "reply" in s:
        return TASK["must_include"] in s["reply"]
    return tool_ok(s)


def first_fail(run):                  # (step number, what broke)
    ref = REF + ["stop"] * len(run["steps"])
    for i, s in enumerate(run["steps"], 1):
        t = s.get("tool", "reply")
        if t != ref[i - 1]:
            return i, "expected " + ref[i - 1]
        if not step_ok(s):
            return i, t
    return None


def pass_hat_k(n, c, k):              # tau-bench: all k tries pass
    return comb(c, k) / comb(n, k)


if __name__ == "__main__":
    print("run outcome tools steps first_fail")
    for r in RUNS:
        print(f'{r["id"]:3} {outcome(r)!s:7} {tools_ok(r)!s:5} '
              f'{steps_ok(r)!s:5} {first_fail(r)}')
    n = len(RUNS)
    c = sum(outcome(r) for r in RUNS)
    good = sum(outcome(r) and tools_ok(r) and steps_ok(r) for r in RUNS)
    print(f"outcome {c}/{n}, all three {good}/{n}")
    fails = Counter(f[1] for r in RUNS if (f := first_fail(r)))
    print("first failures:", fails.most_common())
    for k in (1, 2, 4, 8):
        print(f"pass^{k} = {pass_hat_k(n, c, k):.3f}")
