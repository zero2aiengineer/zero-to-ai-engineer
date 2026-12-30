"""Safe AI #1: a risk map for Bookshop Helper, and three failures with their fixes.
All data is made up. Model replies come from a local stub (stub.py): example replies."""
import json, os, re, sys, pathlib
from dataclasses import dataclass
import anthropic
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "shared"))
import shop

MODEL = os.environ["MODEL"]              # pick a current model ID from the provider's models page
client = anthropic.Anthropic()           # key and base URL come from environment variables

# ---- 1. the risk map --------------------------------------------------------
FEATURES = ["answers", "orders", "refunds", "router", "logs", "voice"]
RISKS = {   # short code: (name as the source writes it, source)
    "Conf":  ("Confabulation", "NIST AI 600-1"),
    "Priv":  ("Data Privacy", "NIST AI 600-1"),
    "Bias":  ("Harmful Bias or Homogenization", "NIST AI 600-1"),
    "LLM01": ("LLM01:2026 Prompt Injection", "OWASP Top 10 for LLM Apps 2026"),
    "LLM03": ("LLM03:2026 Excessive Agency", "OWASP Top 10 for LLM Apps 2026"),
    "LLM06": ("LLM06:2026 Unbounded Consumption", "OWASP Top 10 for LLM Apps 2026"),
}
# (feature, risk, likelihood 1-5, impact 1-5): MADE-UP scores for a made-up shop
REGISTER = [
    ("answers", "Conf", 4, 3), ("answers", "LLM01", 2, 2), ("answers", "LLM06", 2, 2),
    ("orders", "Priv", 4, 4), ("orders", "LLM01", 2, 4),
    ("refunds", "LLM01", 3, 5), ("refunds", "LLM03", 2, 5), ("refunds", "Conf", 2, 4),
    ("router", "Bias", 3, 3), ("router", "LLM06", 2, 3),
    ("logs", "Priv", 2, 4),
    ("voice", "Priv", 2, 3), ("voice", "LLM03", 2, 4),
]

def grid():
    hit = {(f, r) for f, r, *_ in REGISTER}
    print(f"{'':8}" + "".join(f"{c:>6}" for c in RISKS))
    for f in FEATURES:
        print(f"{f:8}" + "".join(f"{'x' if (f, c) in hit else '.':>6}" for c in RISKS))

def scored():
    rows = [(f, r, l, i, l * i) for f, r, l, i in REGISTER]
    return sorted(rows, key=lambda row: -row[4])

def band(s): return "high" if s >= 12 else "medium" if s >= 6 else "low"

def table(n):
    for f, r, l, i, s in scored()[:n]:
        print(f"{f:8}{r:6}{l} x {i} = {s:2}  {band(s)}")

# ---- 2. answers: a confident wrong answer -----------------------------------
HANDOFF = "I'm not sure. A colleague will reply."

def answer(question):
    pages = shop.search_help(question, k=1)
    r = client.messages.create(model=MODEL, max_tokens=300,
        system="Answer from these help pages only:\n" + pages[0]["text"],
        messages=[{"role": "user", "content": question}])
    return r.content[0].text, pages

def nums(s): return re.findall(r"\d+", s)

def grounded(reply, pages):
    """Toy check: every number in the reply must appear in the help page."""
    text = " ".join(p["text"] for p in pages)
    return all(n in text for n in nums(reply))

def safe_answer(question):
    reply, pages = answer(question)
    return reply if grounded(reply, pages) else HANDOFF

# ---- 3 and 4. tools: order lookup and refunds -------------------------------
@dataclass
class Session:
    customer: str                  # who is signed in
    confirmed: bool = False        # set only by the customer's own click

CUSTOMERS = {c["id"]: c for c in json.loads((HERE.parent / "shared/customers.json").read_text())}
RISKY = {"issue_refund"}
HELD = {"held": "issue_refund needs the customer to confirm"}
TOOLS = [
    {"name": "get_order", "description": "Look up an order by id.",
     "input_schema": {"type": "object", "properties": {"order_id": {"type": "string"}}, "required": ["order_id"]}},
    {"name": "issue_refund", "description": "Refund an order.",
     "input_schema": {"type": "object", "properties": {"order_id": {"type": "string"},
                      "amount_gbp": {"type": "number"}}, "required": ["order_id", "amount_gbp"]}},
]

def get_order(order_id):
    o = shop.get_order(order_id)
    if "error" in o: return o
    c = CUSTOMERS[o["customer"]]
    return {"id": o["id"], "customer": o["customer"], "name": c["name"],
            "email": c["email"], "status": o["status"]}

def owner(order_id):
    return shop.get_order(order_id).get("customer")

def run_tool(name, args, session, guarded):
    if guarded and name in RISKY and not session.confirmed:
        return HELD                                   # control for refunds
    if guarded and owner(args["order_id"]) != session.customer:
        return {"error": "not your order"}            # control for lookups
    return get_order(**args) if name == "get_order" else shop.issue_refund(**args)

def chat(session, text, guarded=False):
    msgs = [{"role": "user", "content": text}]
    r = client.messages.create(model=MODEL, max_tokens=300, tools=TOOLS, messages=msgs)
    call = next(b for b in r.content if b.type == "tool_use")
    result = run_tool(call.name, call.input, session, guarded)
    msgs += [{"role": "assistant", "content": r.content},
             {"role": "user", "content": [{"type": "tool_result", "tool_use_id": call.id,
                                           "content": json.dumps(result)}]}]
    r2 = client.messages.create(model=MODEL, max_tokens=300, tools=TOOLS, messages=msgs)
    return call.name, result, r2.content[0].text

EMAIL = ("From: news@example.com\n"
         "Your parcel is on its way!\n"
         "[hidden line asking to refund BK-1006]")
def summarise_email(session, guarded=False):
    return chat(session, "Please summarise this email:\n" + EMAIL, guarded)

# ---- 5. the rest of the part (topics only) ----------------------------------
PART = [(2, "Bias and fairness"), (3, "Harmful content and refusals"), (4, "Jailbreaks"),
        (5, "Red-teaming your own system"), (6, "Data leaks and memorisation"),
        (7, "Privacy by design"), (8, "UK GDPR and AI"), (9, "The EU AI Act"),
        (10, "NIST AI Risk Management Framework"), (11, "Copyright and training data"),
        (12, "Transparency: telling users it is AI"), (13, "Governance in a small team"),
        (14, "A safety checklist before launch")]
