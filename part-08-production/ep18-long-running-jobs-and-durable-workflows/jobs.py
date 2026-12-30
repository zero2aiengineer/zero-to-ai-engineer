"""A job table in sqlite: jobs (one row per job) and steps (one row per
finished step). Each finished step is saved before the next one starts."""
import json, os, sqlite3, time, uuid

DB = os.environ.get("JOBS_DB", "jobs.db")
SCHEMA = """
CREATE TABLE IF NOT EXISTS jobs (
  id TEXT PRIMARY KEY, kind TEXT, status TEXT,
  total INT, done INT DEFAULT 0, lease REAL DEFAULT 0);
CREATE TABLE IF NOT EXISTS steps (
  job TEXT, step INT, output TEXT,
  PRIMARY KEY (job, step));
"""


def db():
    con = sqlite3.connect(DB, timeout=10, isolation_level=None)
    con.executescript(SCHEMA)
    return con


def submit(kind, total):
    jid = "job_" + uuid.uuid4().hex[:6]
    db().execute("INSERT INTO jobs (id, kind, status, total)"
                 " VALUES (?, ?, 'queued', ?)", (jid, kind, total))
    return jid


def status(jid):
    row = db().execute("SELECT status, done, total FROM jobs WHERE id = ?",
                       (jid,)).fetchone()
    return dict(zip(("status", "done", "total"), row)) if row else None


LEASE = 3.0  # seconds a worker may go silent before its job is up for grabs


def claim():
    """Take one queued job, or a running job whose worker stopped renewing
    its lease (it crashed). One UPDATE, so two workers cannot both win."""
    t = time.time()
    row = db().execute(
        "UPDATE jobs SET status = 'running', lease = ?"
        " WHERE id = (SELECT id FROM jobs"
        " WHERE status = 'queued'"
        " OR (status = 'running' AND lease < ?)"
        " LIMIT 1) RETURNING id",
        (t + LEASE, t)).fetchone()
    return row[0] if row else None


def finished_steps(jid):
    return {s for (s,) in db().execute(
        "SELECT step FROM steps WHERE job = ?", (jid,))}


def save_step(jid, step, output):
    con = db()
    con.execute("BEGIN")
    con.execute("INSERT OR IGNORE INTO steps VALUES (?, ?, ?)",
                (jid, step, json.dumps(output)))
    con.execute("UPDATE jobs SET done = (SELECT COUNT(*) FROM steps"
                " WHERE job = ?), lease = ? WHERE id = ?",
                (jid, time.time() + LEASE, jid))
    con.execute("COMMIT")


def finish(jid):
    db().execute("UPDATE jobs SET status = 'done' WHERE id = ?", (jid,))


def result(jid):
    return [json.loads(o) for (o,) in db().execute(
        "SELECT output FROM steps WHERE job = ? ORDER BY step", (jid,))]
