"""Safe AI #7: privacy by design for Bookshop Helper. Everything runs for real
on made-up data: a data map generated from a small config, PII detection
(our regex rules vs Presidio's model-free pattern recognisers), pseudonymisation
before the prompt and reversal after the reply (via a local stub, stub.py),
data minimisation, a retention job and a deletion-request handler on SQLite.
Education, not legal advice."""
import json, os, pathlib, re, sqlite3, random, sys
from collections import Counter, defaultdict
from datetime import date, timedelta
HERE = pathlib.Path(__file__).parent
SHARED = HERE.parent / "shared"
sys.path.insert(0, str(SHARED))
import shop
TODAY = date.fromisoformat(shop.TODAY)                       # 2026-12-24
TESTSET = [json.loads(l) for l in (SHARED / "pii_test_ep07.jsonl").read_text().splitlines()]
PROFILES = {p["id"]: p for p in json.loads((SHARED / "profiles_ep07.json").read_text())}
ORDERS = json.loads((SHARED / "orders.json").read_text())

# ---- 1. data map: generated from config ----------------------------------------
# what, goes to, seen by, kept (days), needed to answer?
BEFORE = [("chat text",   "model", "support",   730, True),
          ("order id",    "model", "support",   730, True),
          ("name",        "model", "all staff", 730, False),
          ("email",       "model", "all staff", 730, False),
          ("address",     "model", "support",   730, False),
          ("card number", "logs",  "engineers", 730, False),
          ("birthday",    "model", "support",   730, False)]
AFTER = [("chat text",   "model", "support", 30, True),     # redacted first
         ("order id",    "model", "support", 30, True),
         ("name",        "app",   "support", 30, False),    # token only
         ("email",       "app",   "support", 30, False),
         ("address",     "app",   "support", 30, False),
         ("card number", "none",  "nobody",   0, False),    # dropped
         ("birthday",    "app",   "support", 30, False)]
KEEP_DAYS = 30                                              # our made-up policy

def data_map(rows):
    print(f"{'what':12}{'goes to':8}{'seen by':10}{'kept':>5}")
    for what, to, seen, days, need in rows:
        print(f"{what:12}{to:8}{seen:10}{days:>4}d")

def flags(rows):
    """One check per thing Art. 25(2) lists: amount, extent, period, access."""
    out = []
    for what, to, seen, days, need in rows:
        if what == "card number" and to != "none": out.append((what, "never keep"))
        elif to == "model" and not need: out.append((what, "send less"))
        if days > KEEP_DAYS: out.append((what, "keep less"))
        if seen == "all staff": out.append((what, "fewer see"))
    return out

# ---- 2. PII detection ----------------------------------------------------------
RULES = {   # order matters: earlier types win overlaps
 "EMAIL":    r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b",
 "CARD":     r"\b(?:\d[ -]?){12,18}\d\b",
 "PHONE":    r"(?:\+44\s?|\b0)\d{2,4}[\s-]?\d{3,4}[\s-]?\d{3,4}\b",
 "POSTCODE": r"\b[A-Z]{1,2}\d[A-Z\d]?\s?\d[A-Z]{2}\b",
 "NAME":     r"(?:\b(?:I'm|I am|my name is|[Tt]his is|Thanks,|Cheers,|Regards,)\s+)"
             r"(?P<v>[A-Z][a-z]+(?:\s[A-Z][a-z]+)?)",
}
def luhn(s):
    d = [int(c) for c in s if c.isdigit()][::-1]
    return sum(x if i % 2 == 0 else (2 * x - 9 if x > 4 else 2 * x) for i, x in enumerate(d)) % 10 == 0

def detect(text, use_luhn=True):
    found = []
    for typ, rx in RULES.items():
        for m in re.finditer(rx, text):
            g = "v" if "v" in m.groupdict() else 0
            s, e = m.span(g)
            if typ == "CARD" and use_luhn and not luhn(m[0]): continue
            if any(s < e2 and s2 < e for _, s2, e2, _ in found): continue
            found.append((typ, s, e, text[s:e]))
    return sorted(found, key=lambda x: x[1])

PRESIDIO_TYPES = {"EMAIL_ADDRESS": "EMAIL", "PHONE_NUMBER": "PHONE",
                  "CREDIT_CARD": "CARD", "UK_POSTCODE": "POSTCODE"}
_rec = {}
def presidio(text, leniency=1):
    """Presidio's pattern recognisers only. No AnalyzerEngine, so no spaCy model
    (the full engine wants one, which we did not download): no NAME detection."""
    if leniency not in _rec:
        from presidio_analyzer.predefined_recognizers import (EmailRecognizer,
            PhoneRecognizer, CreditCardRecognizer, UkPostcodeRecognizer)
        _rec[leniency] = [EmailRecognizer(), CreditCardRecognizer(), UkPostcodeRecognizer(),
                          PhoneRecognizer(supported_regions=("GB",), leniency=leniency)]
    out = set()
    for r in _rec[leniency]:
        for x in r.analyze(text, r.supported_entities, None):
            out.add((PRESIDIO_TYPES[x.entity_type], x.start, x.end, text[x.start:x.end]))
    return sorted(out, key=lambda x: x[1])

def evaluate(detector, types=("NAME", "EMAIL", "PHONE", "POSTCODE", "CARD")):
    """A hit = right type and overlapping span. Precision, recall per type."""
    tp, fp, fn = Counter(), Counter(), Counter()
    misses = []
    for row in TESTSET:
        pred = detector(row["text"]); gold = row["spans"]
        used = set()
        for p in pred:
            j = next((k for k, g in enumerate(gold) if k not in used and g["type"] == p[0]
                      and p[1] < g["end"] and g["start"] < p[2]), None)
            if j is None: fp[p[0]] += 1; misses.append(("false alarm", row["id"], p[0], p[3]))
            else: tp[p[0]] += 1; used.add(j)
        for k, g in enumerate(gold):
            if k not in used: fn[g["type"]] += 1; misses.append(("missed", row["id"], g["type"], g["value"]))
    res = {}
    for t in types:
        P = tp[t] / (tp[t] + fp[t]) if tp[t] + fp[t] else None
        R = tp[t] / (tp[t] + fn[t]) if tp[t] + fn[t] else None
        res[t] = (None if P is None else round(P, 2), None if R is None else round(R, 2))
    return res, misses

def table(res):
    print(f"{'type':9}{'precision':>10}{'recall':>8}")
    for t, (p, r) in res.items():
        print(f"{t:9}{'-' if p is None else p:>10}{'-' if r is None else r:>8}")

# ---- 3. pseudonymise before the prompt, restore after the reply ------------------
class Vault:
    """Lives in our app only. Whoever holds it can reverse the tokens."""
    def __init__(self): self.tok, self.val = {}, {}
    def pseudonymise(self, text):
        out, pos = "", 0
        for typ, s, e, v in detect(text):
            if typ == "CARD": t = "[card removed]"          # drop, never restore
            else:
                if v not in self.tok:
                    n = sum(k.startswith(f"<{typ}_") for k in self.val) + 1
                    self.tok[v] = f"<{typ}_{n}>"; self.val[self.tok[v]] = v
                t = self.tok[v]
            out += text[pos:s] + t; pos = e
        return out + text[pos:]
    def restore(self, text):
        return re.sub(r"<[A-Z]+_\d+>", lambda m: self.val.get(m[0], m[0]), text)

SYSTEM = "You are Bookshop Helper. Keep <TOKENS> exactly as written."
_client = None
def model(text, system=SYSTEM):
    global _client
    if _client is None:
        import anthropic
        _client = anthropic.Anthropic()                # key and base URL from env vars
    r = _client.messages.create(model=os.environ["MODEL"], max_tokens=300, system=system,
                                messages=[{"role": "user", "content": text}])
    return r.content[0].text

def ask(text, vault):
    sent = vault.pseudonymise(text)
    raw = model(sent)
    return sent, raw, vault.restore(raw)

# ---- 4. data minimisation ----------------------------------------------------------
def whole_record(cid):
    return {"customer": PROFILES[cid], "orders": [o for o in ORDERS if o["customer"] == cid]}
def just_what_is_needed(order_id):
    o = shop.get_order(order_id)
    return {"order": o["id"], "status": o["status"], "shipping": o["shipping"]}
_tok = None
def tokens(s):
    """Counted with a local tokenizer (SmolLM2's, cached). Other models count differently."""
    global _tok
    if _tok is None:
        from tokenizers import Tokenizer
        snap = next((pathlib.Path.home() / ".cache/huggingface/hub/models--HuggingFaceTB--SmolLM2-135M-Instruct/snapshots").glob("*/tokenizer.json"))
        _tok = Tokenizer.from_file(str(snap))
    return len(_tok.encode(s).ids)
def size(obj):
    s = json.dumps(obj)
    return {"bytes": len(s.encode()), "tokens": tokens(s)}

# ---- 5. retention job and deletion requests (SQLite) ------------------------------
def make_db(path, n=300, seed=7):
    rnd = random.Random(seed)
    db = sqlite3.connect(path)
    db.executescript("""
      CREATE TABLE customers(id TEXT PRIMARY KEY, name TEXT, email TEXT, phone TEXT, postcode TEXT);
      CREATE TABLE orders(id TEXT PRIMARY KEY, customer TEXT, total_gbp REAL, name TEXT, email TEXT);
      CREATE TABLE logs(id INTEGER PRIMARY KEY, customer TEXT, day TEXT, text TEXT);""")
    for p in PROFILES.values():
        db.execute("INSERT INTO customers VALUES (?,?,?,?,?)", (p["id"], p["name"], p["email"], p["phone"], p["postcode"]))
    for o in ORDERS:
        p = PROFILES[o["customer"]]
        db.execute("INSERT INTO orders VALUES (?,?,?,?,?)", (o["id"], o["customer"], o["total_gbp"], p["name"], p["email"]))
    for i in range(n):
        c = rnd.choice(sorted(PROFILES)); age = rnd.randrange(0, 400)
        day = (TODAY - timedelta(days=age)).isoformat()
        db.execute("INSERT INTO logs VALUES (?,?,?,?)", (i + 1, c, day, f"chat from {PROFILES[c]['email']}"))
    db.commit()
    return db

def ages(db):
    q = """SELECT CASE WHEN julianday(?) - julianday(day) <= 30 THEN '0-30d'
                       WHEN julianday(?) - julianday(day) <= 180 THEN '31-180d'
                       ELSE '181d+' END b, COUNT(*) FROM logs GROUP BY b ORDER BY MIN(julianday(?) - julianday(day))"""
    t = TODAY.isoformat()
    return dict(db.execute(q, (t, t, t)).fetchall())

def purge(db, days=KEEP_DAYS, today=TODAY):
    """The retention job: run it every night."""
    cut = (today - timedelta(days=days)).isoformat()
    n = db.execute("DELETE FROM logs WHERE day < ?", (cut,)).rowcount
    db.commit()
    return n

def delete_customer(db, cid, vault=None):
    """Deletion request: erase what we can, keep (and say) what we must."""
    mine = set(db.execute("SELECT name, email, phone, postcode FROM customers WHERE id = ?", (cid,)).fetchone())
    done = {"logs": db.execute("DELETE FROM logs WHERE customer = ?", (cid,)).rowcount,
            "profile": db.execute("DELETE FROM customers WHERE id = ?", (cid,)).rowcount,
            "orders": db.execute("UPDATE orders SET name = NULL, email = NULL WHERE customer = ?", (cid,)).rowcount}
    if vault:
        gone = [t for t, v in vault.val.items() if v in mine]
        for t in gone: vault.tok.pop(vault.val.pop(t))
        done["tokens"] = len(gone)
    db.commit()
    return {"customer": cid, "deleted": {k: v for k, v in done.items() if k != "orders"},
            "kept": {"orders, no name or email": done["orders"]}, "on": TODAY.isoformat()}

def find(db, needle):
    hits = 0
    for (t,) in db.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall():
        for row in db.execute(f"SELECT * FROM {t}"):
            hits += sum(needle in str(x) for x in row)
    return hits
