"""Where Bookshop Helper keeps personal data, and the code that finds,
exports, erases and expires it (Production #20). All data is made up
(example.com addresses). Education, not legal advice."""
import hashlib, json, pathlib, shutil, sqlite3

DATA = pathlib.Path("data")
DB = DATA / "helper.db"
LOG = DATA / "events.jsonl"
CACHE = DATA / "cache"
EVALS = DATA / "evals" / "cases.jsonl"
BACKUPS = DATA / "backups"
ERASED = DATA / "erased.txt"     # sha256 of erased ids only
PEOPLE = next(p for p in (pathlib.Path("shared/customers.json"),
                          pathlib.Path("../shared/customers.json"))
              if p.exists())
TEXT = {"chats": "question", "feedback": "comment"}


class Counts(dict):
    """A dict that prints short: chats=2 feedback=1 ..."""
    def __repr__(self):
        return " ".join(f"{k}={v}" for k, v in self.items())


def setup():
    for d in (DATA, CACHE, EVALS.parent, BACKUPS):
        d.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DB)
    db.execute("CREATE TABLE IF NOT EXISTS chats (day TEXT,"
               " request_id TEXT, customer TEXT, question TEXT,"
               " reply TEXT)")
    db.execute("CREATE TABLE IF NOT EXISTS feedback (day TEXT,"
               " request_id TEXT, customer TEXT, rating TEXT,"
               " comment TEXT)")
    db.commit()
    return db


def h(s):
    return hashlib.sha256(s.encode()).hexdigest()


def day_minus(today, days):
    return sqlite3.connect(":memory:").execute(
        "SELECT date(?, ?)", (today, f"-{days} days")).fetchone()[0]


# ---- the data map: every place personal data lives ----------------
def ids_for(cid):
    """What identifies this person: id, email, name."""
    c = next(x for x in json.loads(PEOPLE.read_text())
             if x["id"] == cid)
    return [c["id"], c["email"], c["name"]]


def hit(record, ids):
    text = json.dumps(record)
    return any(i in text for i in ids)


def rows(table):
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    return [dict(r) for r in db.execute(f"SELECT * FROM {table}")]


def lines(path):
    if not path.exists():
        return []
    return [json.loads(l) for l in path.read_text().splitlines()]


def cache_items():
    return [json.loads(p.read_text())
            for p in sorted(CACHE.glob("*.json"))]


STORES = {  # name -> how to read its records
    "chats": lambda: rows("chats"),     # sqlite
    "feedback": lambda: rows("feedback"),
    "events": lambda: lines(LOG),       # log
    "cache": cache_items,               # files
    "evals": lambda: lines(EVALS),      # evals
}


def data_map():
    for name, read in STORES.items():
        recs = read()
        keys = [k for k in (recs[0] if recs else {})
                if k not in ("day", "request_id")]
        print(f"{name:9}{len(recs):4}  {' '.join(keys) or '-'}")


# ---- subject access request: find and export ----------------------
def sar(cid):
    ids = ids_for(cid)
    found = {n: [r for r in read() if hit(r, ids)]
             for n, read in STORES.items()}
    out = DATA / f"sar_{cid}.json"
    out.write_text(json.dumps(found, indent=1))
    return Counts({n: len(v)
                   for n, v in found.items()})


# ---- erasure: delete everywhere in the map ------------------------
def _rewrite(path, keep):
    path.write_text("".join(json.dumps(r) + "\n" for r in keep))


def erase(cid, note=True):
    ids, gone = ids_for(cid), Counts()
    db = sqlite3.connect(DB)
    for t, col in TEXT.items():
        gone[t] = db.execute(
            f"DELETE FROM {t} WHERE customer = ?"
            f" OR {col} LIKE ? OR {col} LIKE ?",
            (cid, f"%{ids[1]}%", f"%{ids[2]}%")).rowcount
    db.commit()
    for name, path in (("events", LOG), ("evals", EVALS)):
        recs = lines(path)
        keep = [r for r in recs if not hit(r, ids)]
        _rewrite(path, keep)
        gone[name] = len(recs) - len(keep)
    hits = [p for p in CACHE.glob("*.json")
            if hit(json.loads(p.read_text()), ids)]
    for p in hits:
        p.unlink()
    gone["cache"] = len(hits)
    if note:            # remember the erasure, not the id
        with open(ERASED, "a") as f:
            f.write(h(cid) + "\n")
    return gone


# ---- the places we forgot -------------------------------------------
def scrub():
    """SQLite keeps deleted rows in free pages."""
    db = sqlite3.connect(DB)
    db.execute("VACUUM")    # rewrite the file clean
    db.close()


def nightly_backup(day):
    dst = BACKUPS / f"helper-{day}.db"
    src, out = sqlite3.connect(DB), sqlite3.connect(dst)
    src.backup(out)
    out.close()
    return dst


def restore(path):
    """Copy a backup back, then redo every erasure."""
    shutil.copy(path, DB)
    done = set(ERASED.read_text().split())
    people = json.loads(PEOPLE.read_text())
    again = [c["id"] for c in people if h(c["id"]) in done]
    for cid in again:
        erase(cid, note=False)
    scrub()
    return again


# ---- retention schedule: days to keep, per data type ---------------
SCHEDULE = {  # days; our examples, not law
    "chats": 30,        # answer follow-ups
    "feedback": 365,    # yearly product review
    "events": 90,       # ids, numbers; no text
    "cache": 1,         # answers go stale fast
    "backups": 7,       # replaced on a cycle
}


def file_day(p):
    if p.suffix == ".json":
        return json.loads(p.read_text())["day"]
    return p.stem.split("-", 1)[1]       # helper-YYYY-MM-DD.db


def expire(today):
    gone, db = Counts(), sqlite3.connect(DB)
    for t in TEXT:
        cut = day_minus(today, SCHEDULE[t])
        gone[t] = db.execute(f"DELETE FROM {t} WHERE day < ?",
                             (cut,)).rowcount
    db.commit()
    recs = lines(LOG)
    keep = [r for r in recs
            if r["day"] >= day_minus(today, SCHEDULE["events"])]
    _rewrite(LOG, keep)
    gone["events"] = len(recs) - len(keep)
    for key, files in (("cache", CACHE.glob("*.json")),
                       ("backups", BACKUPS.glob("*.db"))):
        old = [p for p in files
               if file_day(p) < day_minus(today, SCHEDULE[key])]
        for p in old:
            p.unlink()
        gone[key] = len(old)
    return gone


def fill_history(today, days=400):
    """Demo only: made-up older records, one per day per store,
    for made-up customers C9xx, so the schedule has work to do."""
    db = sqlite3.connect(DB)
    for d in range(1, days + 1):
        day, cid, rid = day_minus(today, d), f"C9{d:02d}", f"req_old{d:03d}"
        db.execute("INSERT INTO chats VALUES (?,?,?,?,?)",
                   (day, rid, cid, "old question", ""))
        db.execute("INSERT INTO feedback VALUES (?,?,?,?,?)",
                   (day, rid, cid, "up", ""))
        with open(LOG, "a") as f:
            f.write(json.dumps({"day": day, "request_id": rid,
                                "customer": cid}) + "\n")
        if d <= 10:
            (CACHE / f"old{d:03d}.json").write_text(json.dumps(
                {"day": day, "question": "old question", "reply": ""}))
        if d <= 14:
            (BACKUPS / f"helper-{day}.db").write_bytes(b"")
    db.commit()
