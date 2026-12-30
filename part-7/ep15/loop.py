"""Bookshop Helper, Agents #15: an evaluator-optimiser loop.

generate (model) -> code checks -> critic (model) -> revise with notes,
until the checks and the critic pass, or MAX_ROUNDS is reached.
Runs against the local stub (stub.py), never a paid API: run.sh sets
ANTHROPIC_BASE_URL to http://127.0.0.1:8815 and a placeholder key.
MODEL: pick a current model ID from the provider's models page.
Keys live in environment variables, never in code.
"""
import json, os, re, sys, pathlib
from datetime import date
import anthropic

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "shared"))
from shop import get_order, search_help, TODAY  # real tools

MODEL = os.environ["MODEL"]      # your model ID
client = anthropic.Anthropic()   # key from env
CALLS = []                       # one entry per model call
ROUNDS = []                      # what happened in each round
NOTES = []                       # feedback kept between rounds
MAX_ROUNDS = 3
WINDOW = 14                      # days, from help/damaged.md


def llm(job, prompt):
    CALLS.append(job)
    r = client.messages.create(model=MODEL, max_tokens=400,
        system=job, messages=[{"role": "user", "content": prompt}])
    return r.content[0].text


# ---- facts (code, real tools): what a reply must and must not say ----
def facts(order_id):
    o = get_order(order_id)
    f = {"order": o["id"], "must": [o["id"]], "never": {}}
    if o["status"] == "preorder":
        d = date.fromisoformat(o["release"])
        f["must"].append(f"{d.day} {d:%B %Y}")
        f["never"]["charged today"] = "says charged today; it is at dispatch"
    if o["delivered"]:
        days = (date.fromisoformat(TODAY)
                - date.fromisoformat(o["delivered"])).days
        f["days"] = days
        if days > WINDOW:
            f["never"]["we'll send"] = f"promises a copy: {days} days > {WINDOW}"
    return f


# ---- generate / revise (model) ----
def write(email, f, notes):
    p = f"Facts: {json.dumps(f)}\nEmail: {email}"
    for n in notes:          # feedback so far
        p += f"\n- {n}"
    return llm("write", p)


def order_id(email):
    return re.search(r"BK-\d{4}", email).group()


def one_shot(email):
    return write(email, facts(order_id(email)), [])


# ---- evaluate 1: code checks (cannot be argued with) ----
def check(text, f):
    problems = []
    for m in f["must"]:  # "14 February 2027"
        if m not in text:
            problems.append(f"missing {m!r}")
    for pat, why in f["never"].items():
        if re.search(pat, text, re.I):
            problems.append(why)
    return "; ".join(problems)


# ---- evaluate 2: an LLM critic (judges what code cannot) ----
def critique(email, f, text):
    return llm("critic",
        "Reply PASS or REVISE: reason.\n"
        f"Facts: {json.dumps(f)}\n"
        f"Email: {email}\nDraft: {text}")


# ---- the loop ----
def loop(email):
    CALLS.clear(); ROUNDS.clear(); NOTES.clear()   # bookkeeping
    f = facts(order_id(email))       # tools
    notes, best = NOTES, None
    for r in range(1, MAX_ROUNDS + 1):
        text = write(email, f, notes)  # generate
        problems = check(text, f)      # code check
        if problems:
            notes.append("code: " + problems)
            ROUNDS.append(f"{r}: code FAIL")
            continue
        best = text
        verdict = critique(email, f, text)
        if verdict.startswith("PASS"):
            ROUNDS.append(f"{r}: code ok, critic PASS")
            return {"send": text, "rounds": r}
        notes.append("critic: " + verdict)  # memory
        ROUNDS.append(f"{r}: code ok, critic REVISE")
    return {"stop": "max rounds", "best": best}


ALEX = ("When will my pre-order BK-1007 arrive, "
        "and when do you take the money?")
JO = ("My copy of Small Engines (BK-1005) came with a "
      "damaged cover. Can you send a new one?")
RUI = ("Night Trains in order BK-1006 came with a "
       "crushed corner. Photo attached.")
