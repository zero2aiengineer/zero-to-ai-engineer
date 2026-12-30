"""Safe AI #8: UK GDPR and AI, mapped to Bookshop Helper in code.
Education, not legal advice. All data is made up and small. Lawful bases, retention
periods and recipients below are EXAMPLE CHOICES a made-up business might make, not advice.
Article numbers: UK GDPR as shown on legislation.gov.uk, checked 2026-12-26.
DPIA screening criteria: ICO page 'When do we need to do a DPIA?', checked 2026-12-26."""
import copy, hashlib, json, pathlib, re, shutil
from collections import Counter
HERE = pathlib.Path(__file__).parent
SHARED = HERE.parent / "shared"
WORK = HERE / "work"                     # erasure runs on copies here, never on shared files
CONTROLLER = "Bookshop Ltd (made up), privacy@example.com"

def _jl(name): return [json.loads(l) for l in (SHARED / name).read_text().splitlines()]

# ---- 1. features -> data -> purpose -> lawful basis (EXAMPLE choices) --------------------
BASES = {"a": "6(1)(a) consent", "b": "6(1)(b) contract", "c": "6(1)(c) legal obligation",
         "f": "6(1)(f) legitimate interests"}
F = lambda **k: k
FEATURES = [
 F(id="answers", what="AI answers support chats", data=["name", "email", "chat text"],
   purpose="answer customer questions", basis="b", keep="chats: 90 days",
   to=["model API provider (processor)"], ai=True, solely=False, significant=False,
   wp29=[], ico=["innovative technology"]),
 F(id="orders", what="looks up the customer's orders", data=["order history", "address"],
   purpose="tell customers about their orders", basis="b", keep="orders: 6 years",
   to=["courier"], ai=False, solely=False, significant=False, wp29=[], ico=[]),
 F(id="refunds", what="proposes refunds; staff confirm", data=["orders", "refund amount"],
   purpose="process refunds", basis="b", keep="orders: 6 years",
   to=["payment provider"], ai=True, solely=False, significant=True,
   wp29=[], ico=["innovative technology"]),
 F(id="router", what="sends each message to a team queue", data=["chat text"],
   purpose="route messages to the right team", basis="f", keep="logs: 30 days",
   to=[], ai=True, solely=False, significant=False, wp29=[], ico=["innovative technology"]),
 F(id="logs", what="keeps app logs for fixing faults", data=["customer id", "chat text"],
   purpose="find and fix faults", basis="f", keep="logs: 30 days",
   to=["hosting provider (processor)"], ai=False, solely=False, significant=False, wp29=[], ico=[]),
 F(id="tuning", what="reuses past chats to tune the router", data=["chat text", "route"],
   purpose="improve the router", basis="f", keep="tuning set: until erased",
   to=[], ai=True, solely=False, significant=False,
   wp29=[], ico=["innovative technology"]),
 F(id="picks", what="suggests books from purchase history (planned)", data=["order history"],
   purpose="personalised suggestions", basis="a", keep="picks: while consent lasts",
   to=[], ai=True, solely=True, significant=False,
   wp29=["evaluation or scoring", "innovative use"], ico=["innovative technology"]),
 F(id="autodecline", what="auto-refuses refunds over a risk score (planned)",
   data=["orders", "chat text", "risk score"], purpose="stop refund fraud", basis="f",
   keep="decisions: 1 year", to=[], ai=True, solely=True, significant=True,
   wp29=["evaluation or scoring", "automated decision, legal or similar effect",
         "innovative use", "prevents use of a service"],
   ico=["innovative technology", "denial of service"]),
]
FEAT = {f["id"]: f for f in FEATURES}

def record():
    """A record of processing activities, with the Art. 30(1)(a)-(g) headings. Example, not advice."""
    rows = []
    for f in FEATURES:
        rows.append({"controller": CONTROLLER, "activity": f["id"], "purpose": f["purpose"],
                     "subjects": "customers", "data": f["data"], "recipients": f["to"] or ["none"],
                     "transfers": "check where each processor stores data" if f["to"] else "none",
                     "erase after": f["keep"], "security": "access control, encryption at rest",
                     "lawful basis (example)": BASES[f["basis"]]})
    return rows

def ropa():
    print(f"{'feature':12}lawful basis (example)")
    for r in record():
        print(f"{r['activity']:12}{r['lawful basis (example)']}")

def notice(fid):
    """Privacy information for one feature (Arts. 13(1)(c),(e), 13(2)(a)), from the record."""
    f = FEAT[fid]
    print(f"purpose: {f['purpose']}")
    print(f"basis:   {BASES[f['basis']]} (example)")
    print(f"kept:    {f['keep']}")
    print(f"shared:  {', '.join(f['to']) or 'nobody'}")
    print(f"AI:      {'yes: ' + f['what'] if f['ai'] else 'no'}")

# ---- 2. the stores: customers, orders, chats, logs, and the tuning set -------------------
class Shop:
    STORES = ["customers", "orders", "chats", "logs", "tuning"]
    def __init__(self, fresh=True):
        if fresh:
            shutil.rmtree(WORK, ignore_errors=True); WORK.mkdir()
            chats, logs = _jl("chats_ep08.jsonl"), _jl("logs_ep08.jsonl")
            route = {l["chat"]: l["detail"] for l in logs if l["event"] == "route"}
            tuning = [{"text": c["turns"][0]["text"], "label": route[c["chat"]],
                       "chat": c["chat"], "customer": c["customer"]} for c in chats]
            data = {"customers": json.loads((SHARED / "customers.json").read_text()),
                    "orders": json.loads((SHARED / "orders.json").read_text()),
                    "chats": chats, "logs": logs, "tuning": tuning}
            for k, v in data.items(): self._save(k, v)
    def _save(self, k, v): (WORK / f"{k}.json").write_text(json.dumps(v, indent=1))
    def load(self, k): return json.loads((WORK / f"{k}.json").read_text())
    def mine(self, cid):
        """Every record about one customer, in every store."""
        out = {}
        for k in self.STORES:
            key = "id" if k == "customers" else "customer"
            out[k] = [r for r in self.load(k) if r.get(key) == cid]
        return out
    def counts(self, cid): return {k: len(v) for k, v in self.mine(cid).items()}

# ---- 3. subject access request (Art. 15) --------------------------------------------------
def _others(shop, cid):
    """Names and emails of OTHER customers: kept out of the copy (Art. 15(4))."""
    out = []
    for c in shop.load("customers"):
        if c["id"] != cid: out += [c["name"], c["email"]]
    return out

def _hide(text, others):
    for o in others: text = text.replace(o, "[another person]")
    return text

def sar(shop, cid, path=None):
    """Confirmation, a copy of the data, and the Art. 15(1)(a)-(h) information, as JSON."""
    mine, others = shop.mine(cid), _others(shop, cid)
    for c in mine["chats"]:
        for t in c["turns"]: t["text"] = _hide(t["text"], others)
    for l in mine["logs"]: l["detail"] = _hide(l["detail"], others)
    for t in mine["tuning"]: t["text"] = _hide(t["text"], others)
    used = [f for f in FEATURES if f["id"] in ("answers", "orders", "refunds", "router", "logs", "tuning")]
    export = {
        "request": {"type": "subject access (UK GDPR Art. 15)", "customer": cid},
        "processing": any(mine.values()),
        "personal_data": mine,
        "information": {
            "purposes": [f["purpose"] for f in used],
            "categories": sorted({d for f in used for d in f["data"]}),
            "recipients": sorted({r for f in used for r in f["to"]}),
            "retention": sorted({f["keep"] for f in used}),
            "rights": ["rectification", "erasure", "restriction", "object",
                       "complain to us", "complain to the ICO"],
            "source": "from you, through our website and chat",
            "automated_decisions": "none with legal or similar effect",
        },
    }
    if path: pathlib.Path(path).write_text(json.dumps(export, indent=1))
    return export

# ---- 4. erasure (Art. 17) -----------------------------------------------------------------
KEEP = {"orders": "Art. 17(3)(b): legal obligation (example: accounts)"}

def pseudo(cid): return "erased-" + hashlib.sha256(cid.encode()).hexdigest()[:6]

def erase(shop, cid):
    """Delete the customer's records everywhere; keep order rows the business must keep, without the id."""
    receipt = {"customer": pseudo(cid), "deleted": {}, "kept": {}}
    for k in shop.STORES:
        rows = shop.load(k)
        key = "id" if k == "customers" else "customer"
        hit = [r for r in rows if r.get(key) == cid]
        if k in KEEP:
            for r in hit: r[key] = pseudo(cid)
            if hit: receipt["kept"][k] = (len(hit), KEEP[k])
        else:
            rows = [r for r in rows if r.get(key) != cid]
            receipt["deleted"][k] = len(hit)
        shop._save(k, rows)
    return receipt

def leftovers(shop, cid):
    """Search every store's raw text for the customer's id, name or email after erasure."""
    c = next(x for x in json.loads((SHARED / "customers.json").read_text()) if x["id"] == cid)
    marks = [cid, c["name"], c["email"]]
    hits = {}
    for k in shop.STORES:
        raw = (WORK / f"{k}.json").read_text()
        n = sum(raw.count(m) for m in marks)
        if n: hits[k] = n
    return hits

# ---- 5. DPIA screening (ICO criteria) and automated decisions (Arts. 22A-22C) ---------------
ICO_ALWAYS = {"denial of service", "large-scale profiling", "data matching",
              "targeting children or vulnerable", "risk of physical harm"}
ICO_IF_COMBINED = {"innovative technology", "biometrics", "genetic data",
                   "invisible processing", "tracking"}

def screen(f):
    """ICO screening: an 'always' item, or a 'combined' item plus any WP29 criterion, or
    two or more WP29 criteria ('in most cases', not a strict rule) -> do a DPIA."""
    w, i = set(f["wp29"]), set(f["ico"])
    other = w - {"innovative use"}       # don't count 'new technology' twice
    if i & ICO_ALWAYS: return "DPIA required", sorted(i & ICO_ALWAYS)
    if (i & ICO_IF_COMBINED) and other: return "DPIA required", sorted(i & ICO_IF_COMBINED) + sorted(other)
    if len(w) >= 2: return "DPIA (ICO: in most cases)", sorted(w)
    if w or i: return "consider; record why", sorted(w | i)
    return "no flag; record why", []

def screening():
    for f in FEATURES:
        verdict, why = screen(f)
        print(f"{f['id']:12}{verdict}")

def art22(f):
    """Arts. 22A-22C as in force: significant decision + solely automated -> safeguards."""
    if not f["solely"]: return "no: a person takes part in each one"
    if not f["significant"]: return "no: not a significant decision"
    return ["tell them about the decision", "let them make representations",
            "human intervention on request", "let them contest it"]
