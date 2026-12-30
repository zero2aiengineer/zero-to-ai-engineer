"""Bookshop Helper, Agents #20: durable agents (retries and state).

1. A plain agent run that dies mid-way loses everything.
2. The same run saves a checkpoint (JSON) after each step and resumes.
3. Retries with exponential backoff and jitter on a flaky tool (seeded).
4. An idempotency key so a retried refund is not paid twice.
Runs against the local stub (stub.py), never a paid API: run.sh sets
ANTHROPIC_BASE_URL to http://127.0.0.1:8820 and a placeholder key.
MODEL: pick a current model ID from the provider's models page.
Keys live in environment variables, never in code.
The clock is pretend (sleep adds to CLOCK), so the demo does not wait.
"""
import json, os, random, sys, pathlib
from collections import Counter
import anthropic

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "shared"))
from shop import get_order, search_help        # real tools
from payments import refund, rows, total, reset

MODEL = os.environ["MODEL"]                    # your model ID
client = anthropic.Anthropic(max_retries=0)    # we retry ourselves
MAX_STEPS = 6
CALLS = []                                     # one per model call
CLOCK = [0.0]                                  # pretend seconds
RNG = random.Random(20)                        # seeded jitter
RUI = ("I sent back Atlas of Rain from order "
       "BK-1006. Please refund it. Rui")
TYPO = RUI.replace("BK-1006", "BK-1O06")       # letter O, not zero


class Crash(Exception):
    """Simulated crash: the process dies at this point."""


def tool(name, desc, props):
    return {"name": name, "description": desc,
            "input_schema": {"type": "object", "properties": props,
                             "required": list(props)}}


S = {"type": "string"}
TOOLS = [tool("get_order", "Look up one order by id.", {"order_id": S}),
         tool("search_help", "Search help pages.", {"query": S}),
         tool("issue_refund", "Refund part of an order, GBP.",
              {"order_id": S, "amount_gbp": {"type": "number"}})]
FN = {"get_order": get_order, "search_help": search_help,
         "issue_refund": refund}


def ask(messages):
    CALLS.append(len(messages))
    return client.messages.create(model=MODEL, max_tokens=400,
        tools=TOOLS, messages=messages)


def turn(b, out):                  # assistant tool_use + user result
    return [{"role": "assistant", "content": [
                {"type": "tool_use", "id": b.id, "name": b.name,
                 "input": b.input}]},
            {"role": "user", "content": [
                {"type": "tool_result", "tool_use_id": b.id,
                 "content": json.dumps(out),
                 "is_error": "error" in out}]}]


# ---- 1. plain run: everything lives in memory ----
def run_plain(email, crash_at=None):
    messages = [{"role": "user", "content": email}]
    for step in range(1, MAX_STEPS + 1):
        r = ask(messages)
        if r.stop_reason != "tool_use":
            return r.content[0].text
        b = r.content[-1]
        if step == crash_at:
            raise Crash(f"killed at step {step}")
        out = FN[b.name](**b.input)
        messages += turn(b, out)
        print(f"step {step}: {b.name} done")


# ---- 2. checkpoint: save state after each step ----
def save(path, state):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(state))
    os.replace(tmp, path)          # all or nothing


def load(path, email):
    if path.exists():              # resume
        return json.loads(path.read_text())
    first = {"role": "user", "content": email}
    return {"run": path.stem, "step": 0,  # new run
            "messages": [first]}


def run_durable(email, path, crash_at=None, crash_after=None,
                keys=True):
    s = load(path, email)
    if s["step"]:
        print(f"resume after step {s['step']}")
    for step in range(s["step"] + 1, MAX_STEPS + 1):
        r = ask(s["messages"])
        if r.stop_reason != "tool_use":
            s["step"], s["reply"] = step, r.content[0].text
            save(path, s)
            return s["reply"]
        b = r.content[-1]
        if step == crash_at:
            raise Crash(f"killed at step {step}")
        args = dict(b.input)
        if b.name == "issue_refund" and keys:
            args["key"] = f"{s['run']}-step{step}"
        out = with_retry(lambda: FN[b.name](**args))
        if step == crash_after:    # tool ran, save never happened
            raise Crash(f"killed after step {step}, before save")
        s["messages"] += turn(b, out)
        s["step"] = step
        save(path, s)
        print(f"step {step}: {b.name} saved")


def nokey(email, path, **k):       # the same run, no idempotency key
    return run_durable(email, path, keys=False, **k)


# ---- 3. retries: backoff and jitter ----
TRIES = []                         # (attempt, what happened)


def sleep(seconds):                # pretend clock
    CLOCK[0] += seconds


def with_retry(fn, tries=5, base=1.0, cap=100.0, jitter=True):
    for n in range(tries):
        try:
            out = fn()
            TRIES.append((n + 1, "ok"))
            return out
        except TimeoutError as e:  # transient: worth a retry
            if n == tries - 1:
                TRIES.append((n + 1, "gave up"))
                raise
            wait = min(cap, base * 2 ** n)
            if jitter:
                wait = RNG.uniform(0, wait)
            TRIES.append((n + 1, f"{e}, wait {wait:.2f} s"))
            sleep(wait)


def flaky(fn, down=3.0, p=0.3, seed=20):
    """Down for the first `down` pretend seconds, then
    fails at random (seeded) with chance p."""
    rng = random.Random(seed)
    def call(*a, **k):
        if CLOCK[0] < down or rng.random() < p:
            raise TimeoutError("timed out")
        return fn(*a, **k)
    return call


def hammer(fn, tries=5):           # retry at once, no wait
    for n in range(tries):
        try:
            return fn()
        except TimeoutError:
            TRIES.append((n + 1, f"failed at {CLOCK[0]:.2f} s"))
    return "gave up"


def crowd(n=100, jitter=False, rounds=4, seed=20):
    """n agents hit the same tool outage at t=0 and retry.
    Returns the most retries landing in one 0.1-second slot."""
    rng = random.Random(seed)
    slots = Counter()
    for _ in range(n):
        t = 0.0
        for k in range(rounds):
            wait = min(100.0, 1.0 * 2 ** k)
            t += rng.uniform(0, wait) if jitter else wait
            slots[int(t * 10)] += 1
    return max(slots.values())


# ---- 4. a refund whose reply gets lost ----
def lost_reply(fn, times=1):       # money moves, reply never arrives
    left = [times]
    def call(*a, **k):
        out = fn(*a, **k)
        if left[0]:
            left[0] -= 1
            raise TimeoutError("reply lost")
        return out
    return call


def fresh():                       # clean slate for each demo
    reset()
    CALLS.clear(); TRIES.clear()
    CLOCK[0] = 0.0
    RNG.seed(20)
    for p in pathlib.Path(".").glob("run-*.json"):
        p.unlink()


def catch(fn, *a, **k):            # show a crash instead of a traceback
    try:
        return fn(*a, **k)
    except (Crash, TimeoutError) as e:
        print(f"{type(e).__name__}: {e}")
