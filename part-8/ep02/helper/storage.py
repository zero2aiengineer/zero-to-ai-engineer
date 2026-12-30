"""Storage: the only module that touches the database."""
import sqlite3

db = sqlite3.connect("helper.db",
                     check_same_thread=False)
db.execute("""CREATE TABLE IF NOT EXISTS answers (
  rid TEXT, customer TEXT, question TEXT,
  reply TEXT, prompt TEXT, model_calls INT)""")


def save(rid, customer, question, reply,
         prompt, calls):
    with db:
        db.execute(
            "INSERT INTO answers VALUES (?,?,?,?,?,?)",
            (rid, customer, question, reply,
             prompt, calls))
