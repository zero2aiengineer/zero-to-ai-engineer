"""Analysis queries over the week (Production #17)."""

FLAGGED = "(SELECT DISTINCT request_id FROM signals)"


def response_rate(db):
    votes, reqs = db.execute(
        "SELECT (SELECT COUNT(*) FROM feedback),"
        " (SELECT COUNT(*) FROM requests)").fetchone()
    return votes, reqs, round(votes / reqs, 3)


def thumbs(db):
    q = ("SELECT r.topic, SUM(f.rating = 'down'),"
         " COUNT(*) FROM feedback f JOIN requests r"
         " ON r.id = f.request_id GROUP BY r.topic"
         " ORDER BY 2 DESC")
    return db.execute(q).fetchall()


def by_topic(db, col="topic", where="1=1"):
    q = (f"SELECT {col}, COUNT(*),"
         f" SUM(id IN {FLAGGED}),"
         f" ROUND(AVG(id IN {FLAGGED}), 3)"
         f" FROM requests WHERE {where}"
         f" GROUP BY {col} ORDER BY 4 DESC")
    return db.execute(q).fetchall()


def votes_on_flagged(db, topic):
    q = ("SELECT COUNT(*), SUM(id IN (SELECT request_id"
         " FROM feedback)) FROM requests"
         f" WHERE topic = ? AND id IN {FLAGGED}")
    return db.execute(q, (topic,)).fetchone()


def flagged_questions(db, version):
    q = ("SELECT question, COUNT(*) FROM requests"
         f" WHERE prompt_version = ? AND id IN {FLAGGED}"
         " GROUP BY 1 ORDER BY 2 DESC LIMIT 3")
    return db.execute(q, (version,)).fetchall()


def trace(db, rid):
    q = ("SELECT r.question, r.reply, s.kind, s.detail"
         " FROM requests r JOIN signals s"
         " ON s.request_id = r.id WHERE r.id = ?")
    return db.execute(q, (rid,)).fetchone()
