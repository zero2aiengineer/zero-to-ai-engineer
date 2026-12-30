"""Logging for Bookshop Helper: naive, structured, redacted, sampled, retained."""
import hashlib, json, re, sqlite3

# 1. The naive way: the whole prompt and reply, as plain text.
def naive_log(prompt, reply, path="app.log"):
    with open(path, "a") as f:
        f.write("PROMPT: " + prompt + "\n")
        f.write("REPLY: " + reply + "\n")

# 2. Redaction: regexes for emails, phones and card-like numbers.
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
CARD = re.compile(r"\b\d(?:[ -]?\d){12,15}\b")
PHONE = re.compile(r"\+?\d[\d ]{8,12}\d")

def redact(text):
    text = EMAIL.sub("[EMAIL]", text)
    text = CARD.sub("[CARD]", text)
    return PHONE.sub("[PHONE]", text)

# 3. Structured logs: one JSON object per line.
def log_event(rec, path="events.jsonl"):
    with open(path, "a") as f:
        f.write(json.dumps(rec) + "\n")

# 4. Sampling: keep the full (redacted) payload for about 10% of requests.
def sampled(request_id, percent=10):
    h = hashlib.sha256(request_id.encode()).hexdigest()
    return int(h, 16) % 100 < percent

# 5. Retention: payloads live in sqlite; delete rows older than N days.
def open_db(path="payloads.db"):
    db = sqlite3.connect(path)
    db.execute("CREATE TABLE IF NOT EXISTS payloads"
               " (day TEXT, request_id TEXT, prompt TEXT, reply TEXT)")
    return db

def purge(db, today, days=30):
    cur = db.execute("DELETE FROM payloads"
                     " WHERE day < date(?, ?)",
                     (today, f"-{days} days"))
    db.commit()
    return cur.rowcount

def events(path="events.jsonl"):
    return [json.loads(line) for line in open(path)]

def fill_history(db, today, days):
    """Demo only: one made-up sampled row per day for the last N days."""
    for d in range(days):
        db.execute("INSERT INTO payloads VALUES (date(?, ?), ?, '', '')",
                   (today, f"-{d} days", f"req_old{d:03d}"))
    db.commit()
