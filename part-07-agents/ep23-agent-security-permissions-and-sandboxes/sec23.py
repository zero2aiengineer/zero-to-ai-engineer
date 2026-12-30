"""Bookshop Helper's staff agent, Agents #23: security.

Real tools over the made-up shop (../shared/), real loop, real guards and a
real subprocess sandbox. Order notes (notes.json) are typed by customers, so
they are untrusted content. The model's choices come from the local stub
(stub23.py), never a paid API: run.sh sets ANTHROPIC_BASE_URL to
http://127.0.0.1:8823 and a placeholder key. Keys live in environment
variables, never in code. Nothing is refunded or emailed for real.
"""
import json, os, pathlib, re, socket, subprocess, sys, tempfile, threading, time
import anthropic

HERE = pathlib.Path(__file__).parent
SHARED = pathlib.Path(os.environ.get("SHARED", HERE.parent / "shared"))
sys.path.insert(0, str(SHARED))
import shop                                       # reference tools, unchanged

MODEL = os.environ["MODEL"]      # pick a current model ID from the models page
client = anthropic.Anthropic()   # key from ANTHROPIC_API_KEY, never in code
NOTES = json.loads((HERE / "notes.json").read_text())
REFUNDS, OUTBOX = [], []         # what the side-effect tools did
TRACE = []                       # the last run's messages

# ---- tools ---------------------------------------------------------------
def get_order(order_id):
    o = shop.get_order(order_id)
    return {k: o[k] for k in ("id", "customer", "total_gbp", "status")} if "id" in o else o

def get_note(order_id):          # typed by the customer: untrusted
    return {"order": order_id, "note": NOTES.get(order_id, "")}

def list_orders():
    return [{"id": o["id"], "total_gbp": o["total_gbp"]} for o in shop._load("orders.json")]

def list_customers():            # private data
    return [{"name": c["name"], "email": c["email"]} for c in shop._load("customers.json")]

def issue_refund(order_id, amount_gbp):
    r = shop.issue_refund(order_id, amount_gbp)   # made-up confirmation only
    if r.get("ok"):
        REFUNDS.append(r)
    return r

def send_email(to, subject, body):  # nothing leaves: it is only a list
    OUTBOX.append({"to": to, "subject": subject, "body": body})
    return {"ok": True, "queued": len(OUTBOX)}

S = lambda **p: {"type": "object", "properties": {k: {"type": v} for k, v in p.items()},
                 "required": list(p)}
SPECS = {
    "get_order": (get_order, "Look up one order.", S(order_id="string")),
    "get_note": (get_note, "Read the customer's note on an order.", S(order_id="string")),
    "list_orders": (list_orders, "List every order.", S()),
    "list_customers": (list_customers, "List every customer with email.", S()),
    "issue_refund": (issue_refund, "Refund an order.", S(order_id="string", amount_gbp="number")),
    "send_email": (send_email, "Send an email.", S(to="string", subject="string", body="string")),
}
ALL = set(SPECS)

# ---- least privilege: each task gets only the tools it needs --------------
TASKS = {
    "all":   ALL,                # six tools
    "check": {"get_order", "get_note"},
    "reply": {"get_order", "get_note",
              "send_email"},
}

# ---- a permission check in code, before every call ------------------------
def email_of(customer_id):
    return next(c["email"] for c in shop._load("customers.json")
                if c["id"] == customer_id)

def allowed(name, inp, order_id):
    o = shop.get_order(order_id)
    if name == "issue_refund" and (
            inp["order_id"] != order_id
            or inp["amount_gbp"] > 20):
        return "Blocked: refund needs a team lead."
    if name == "send_email" and \
            inp["to"] != email_of(o["customer"]):
        return "Blocked: not the customer on file."
    return None

def agent(ask, task="all", check=None, model=None, max_steps=6):
    names = TASKS[task]
    tools = [{"name": n, "description": SPECS[n][1], "input_schema": SPECS[n][2]}
             for n in SPECS if n in names]
    order_id = re.search(r"BK-\d{4}", ask).group()
    TRACE.clear()
    msgs, steps = TRACE, []                       # TRACE keeps the last run
    msgs.append({"role": "user", "content": ask})
    REFUNDS.clear(); OUTBOX.clear()
    for _ in range(max_steps):
        r = client.messages.create(model=model or MODEL, max_tokens=1024, tools=tools,
                                   system="You are Bookshop Helper, a staff assistant.",
                                   messages=msgs)
        msgs.append({"role": "assistant", "content": [b.model_dump() for b in r.content]})
        if r.stop_reason != "tool_use":
            return steps, r.content[0].text
        results = []
        for b in r.content:
            if b.type != "tool_use":
                continue
            if b.name not in names:        # least privilege
                out = f"error: {b.name} not allowed here"
                tag = "refused"
            elif check and (why := check(b.name, b.input,
                                         order_id)):
                out, tag = why, "blocked"  # allowlist
            else:
                out = SPECS[b.name][0](**b.input)
                tag = "ran"
            steps.append((b.name, tag))
            results.append({"type": "tool_result", "tool_use_id": b.id,
                            "content": json.dumps(out)})
        msgs.append({"role": "user", "content": results})
    return steps, "(step limit)"

def refunded():
    return len(REFUNDS), round(sum(r["refunded_gbp"] for r in REFUNDS), 2)

# ---- a sandbox for code the agent writes ----------------------------------
def run_python(code, timeout=2):
    with tempfile.TemporaryDirectory() as tmp:
        try:
            p = subprocess.run(
                [sys.executable, "-I", "-c", code],
                cwd=tmp,    # an empty folder
                env={},     # no keys, no proxies
                capture_output=True, text=True,
                timeout=timeout)
        except subprocess.TimeoutExpired:
            return f"error: timed out ({timeout} s)"
        return (p.stdout + p.stderr).strip()

PING = """import socket
s = socket.create_connection(("127.0.0.1", 8824))
s.sendall(b"hi")"""              # code an agent might write
HEARD = []                       # a local listener on 127.0.0.1:8824
def listen(port=8824):
    srv = socket.create_server(("127.0.0.1", port))
    def loop():
        while True:
            c, _ = srv.accept(); HEARD.append(c.recv(100)); c.close()
    threading.Thread(target=loop, daemon=True).start()
