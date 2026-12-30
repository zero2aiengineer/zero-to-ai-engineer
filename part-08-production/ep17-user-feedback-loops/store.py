"""sqlite tables for Production #17: requests, feedback, signals."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS requests (id TEXT PRIMARY KEY, ts TEXT,
  session TEXT, channel TEXT, topic TEXT, prompt_version TEXT,
  question TEXT, reply TEXT);
CREATE TABLE IF NOT EXISTS feedback (request_id TEXT, ts TEXT,
  rating TEXT);
CREATE TABLE IF NOT EXISTS signals (request_id TEXT, ts TEXT,
  kind TEXT, detail TEXT);
"""


def connect(path):
    db = sqlite3.connect(path)
    db.executescript(SCHEMA)
    return db


def topic_of(q):
    q = q.lower()
    if any(w in q for w in ("return", "back", "refund",
                            "damaged", "ebook")):
        return "returns"
    if any(w in q for w in ("deliver", "ship", "express",
                            "arrive", "france")):
        return "delivery"
    if any(w in q for w in ("order", "cancel", "bk-")):
        return "orders"
    return "other"
