"""Bookshop Helper, Agents #11: prompt chaining with gates.

A fixed chain: extract (model) -> gate 1 (code) -> facts (code, real tools)
-> draft (model) -> gate 2 (code) -> send or hand to staff.
Runs against the local stub (stub.py), never a paid API: run.sh sets
ANTHROPIC_BASE_URL to http://127.0.0.1:8811 and a placeholder key.
MODEL: pick a current model ID from the provider's models page.
Keys live in environment variables, never in code.
"""
import json, os, re, sys, pathlib
from datetime import date
import anthropic
from pydantic import BaseModel, Field, ValidationError

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "shared"))
from shop import get_order, search_help, _load, TODAY  # real tools

MODEL = os.environ["MODEL"]      # your model ID
client = anthropic.Anthropic()   # key from env
TRACE = []


def llm(step, prompt):
    """One model call for one small job."""
    TRACE.append("model:" + step)
    r = client.messages.create(model=MODEL, max_tokens=400,
        system=step, messages=[{"role": "user", "content": prompt}])
    return r.content[0].text


# ---- step 1: extract (model) ----
class Ask(BaseModel):
    order_id: str = Field(pattern=r"^BK-\d{4}$")
    issue: str


ASK = "Return JSON with order_id and issue.\n"


def extract(email):
    out = llm("extract", ASK + email["text"])
    return Ask.model_validate_json(out)


# ---- gate 1 (code): is the order real, and theirs? ----
def check_ask(ask, email):
    o = get_order(ask.order_id)
    if "error" in o:
        return False, o["error"]
    who = {c["id"]: c["email"] for c in _load("customers.json")}
    if who[o["customer"]] != email["from"]:
        return False, "order belongs to another customer"
    return True, "ok"


# ---- step 2: facts (code, real tools) ----
WINDOW = 14   # days, from help/damaged.md


def facts(ask):
    o = get_order(ask.order_id)
    days = (date.fromisoformat(TODAY)
            - date.fromisoformat(o["delivered"])).days
    return {"order": o["id"], "title": o["items"][0]["title"],
            "delivered": o["delivered"], "days": days,
            "replace_ok": days <= WINDOW}


# ---- step 3: draft (model) ----
def draft(email, f, fix=""):
    p = f"Facts: {json.dumps(f)}\n"
    p += f"Email: {email['text']}"
    if fix:
        p += f"\nLast draft failed a check: {fix}"
    return llm("draft", p)


# ---- gate 2 (code): is the draft safe to send? ----
PROMISE = re.compile(r"\b(we'll|we will|I'll|I will) "
                     r"(send|refund|replace)", re.I)


def check_draft(text, f):
    if len(text) > 600:
        return False, "longer than 600 characters"
    if f["order"] not in text:
        return False, "does not mention the order id"
    if not f["replace_ok"] and PROMISE.search(text):
        return False, (f"promises a replacement, but "
                       f"{f['days']} days > {WINDOW}")
    return True, "ok"


# ---- the chain: fixed steps, a gate between them ----
def chain(email):
    TRACE.clear()
    try:
        ask = extract(email)
    except ValidationError:
        TRACE.append("gate 1: FAIL")
        return {"stop": "gate 1", "why": "bad extract"}
    ok, why = check_ask(ask, email)
    TRACE.append(f"gate 1: {'ok' if ok else 'FAIL'}")
    if not ok:
        return {"stop": "gate 1", "why": why}
    f = facts(ask)
    TRACE.append("facts")
    text = draft(email, f)
    for attempt in range(2):
        ok, why = check_draft(text, f)
        TRACE.append(f"gate 2: {'ok' if ok else 'FAIL'}")
        if ok:
            return {"send": text, "to_staff": not f["replace_ok"]}
        if attempt == 0:
            text = draft(email, f, fix=why)
    return {"stop": "gate 2", "why": why}


# ---- one big prompt, for comparison ----
def one_prompt(email):
    TRACE.clear()
    ask = re.search(r"BK-\d{4}", email["text"]).group()
    o = get_order(ask)
    TRACE.append("get_order")
    page = search_help("damaged")[0]["text"]
    TRACE.append("search_help")
    return llm("all", f"Answer this customer email.\nOrder: "
               f"{json.dumps(o)}\nHelp: {page}\nEmail: {email['text']}")


def calls():
    return sum(t.startswith("model") for t in TRACE)


JO = {"from": "jo@example.com",
      "text": "Hi, my copy of Small Engines (order BK-1005) "
              "arrived with a damaged cover. Can you help?"}
RUI = {"from": "rui@example.com",
       "text": "Night Trains in order BK-1006 came with a "
               "crushed corner. Photo attached."}
SAM = {"from": "sam@example.com",
       "text": "Order BK-101 had a torn page. Please fix!"}
