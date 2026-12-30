"""Cost tracking for Bookshop Helper (Production #12): one sqlite table of calls.
PRICES ARE MADE UP for teaching. Real prices: check the provider's pricing page."""
import sqlite3

PRICE = {"in": 1.80, "out": 9.00}  # made-up USD/MTok
WRITE, READ = 1.25, 0.10  # made-up multipliers

# the same formula in SQL, so GROUP BY can sum it
P_IN, P_OUT = PRICE["in"], PRICE["out"]
COST_SQL = (f"(input_tokens*{P_IN}"
            f" + cache_creation_input_tokens*{P_IN * WRITE}"
            f" + cache_read_input_tokens*{P_IN * READ}"
            f" + output_tokens*{P_OUT}) / 1e6")

SCHEMA = """CREATE TABLE IF NOT EXISTS calls (
  ts TEXT, request_id TEXT, customer TEXT, feature TEXT,
  prompt_version TEXT, input_tokens INT, output_tokens INT,
  cache_creation_input_tokens INT, cache_read_input_tokens INT)"""


def connect(path):
    db = sqlite3.connect(path)
    db.execute(SCHEMA)
    db.execute("CREATE TABLE IF NOT EXISTS alerts (day TEXT, level TEXT)")
    return db


def cost(u):
    inp = (u["input_tokens"]
        + u["cache_creation_input_tokens"] * WRITE
        + u["cache_read_input_tokens"] * READ)
    out = u["output_tokens"]
    usd = inp * PRICE["in"] + out * PRICE["out"]
    return round(usd / 1e6, 6)


def log_call(db, ts, request_id, customer, feature, version, u):
    db.execute("INSERT INTO calls VALUES (?,?,?,?,?,?,?,?,?)",
               (ts, request_id, customer, feature, version,
                u["input_tokens"], u["output_tokens"],
                u["cache_creation_input_tokens"] or 0,
                u["cache_read_input_tokens"] or 0))
    db.commit()


def by(db, col, where="1=1"):
    q = (f"SELECT {col}, COUNT(*),"
         f" ROUND(SUM({COST_SQL}), 2) FROM calls"
         f" WHERE {where} GROUP BY {col}"
         " ORDER BY 3 DESC")
    return db.execute(q).fetchall()


def spend(db, day):
    q = f"SELECT COALESCE(SUM({COST_SQL}), 0) FROM calls WHERE ts LIKE ?"
    return round(db.execute(q, (day + "%",)).fetchone()[0], 4)
