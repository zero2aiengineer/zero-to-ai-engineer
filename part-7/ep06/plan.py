"""A plan is data: {"steps": [{"tool": ..., "args": {...}}, ...]}.
check_plan() reads it before anything runs; execute() runs it,
step by step, and asks for a new plan when a step fails."""
import inspect, json
import shop
from tools import TOOLS

MAX_STEPS = 8


def check_plan(plan, customer):
    steps, problems = plan.get("steps", []), []
    if not 1 <= len(steps) <= MAX_STEPS:
        problems.append(f"plan has {len(steps)} steps")
    for n, s in enumerate(steps, 1):
        f = TOOLS.get(s.get("tool"))
        if f is None:
            problems.append(f"step {n}: unknown tool {s.get('tool')!r}")
            continue
        want = set(inspect.signature(f).parameters)
        if set(s.get("args", {})) != want:
            problems.append(f"step {n}: args must be {sorted(want)}")
            continue
        oid = s["args"].get("order_id")
        if oid and shop.get_order(oid).get("customer") != customer:
            problems.append(f"step {n}: {oid} is not this customer's")
    return problems


def show(n, step, out):
    arg = ", ".join(str(v) for v in step["args"].values())
    arg = arg if len(arg) <= 22 else arg[:21] + "…"
    print(f"{n}. {step['tool']}({arg}) → "
          f"{'error' if 'error' in out else 'ok'}")


def execute(plan, customer, replan, max_replans=2):
    done, todo, used = [], list(plan["steps"]), 0
    while todo:
        step = todo.pop(0)
        out = TOOLS[step["tool"]](**step["args"])
        done.append({"step": step, "result": out})
        show(len(done), step, out)
        if "error" in out:
            if used == max_replans:
                return done, f"stopped: {used} replans used"
            used += 1
            new = replan(done, out["error"])
            problems = check_plan(new, customer)
            if problems:
                return done, f"stopped: {problems[0]}"
            todo = list(new["steps"])
            print(f"replan {used}: {len(todo)} new step(s)")
    return done, f"done, {used} replan(s)"
