"""After the fire: who was hit, what to tell them, and the timeline,
all read from the real logs (helper.log, events.jsonl)."""
import json, sqlite3, pathlib, datetime, textwrap
HERE = pathlib.Path(__file__).resolve().parent

SQL = """SELECT cid, COUNT(*) FROM log
WHERE prompt = 'v7'
  AND reply LIKE '%approved a%refund%'
GROUP BY cid ORDER BY cid"""


def rows(name):
    return [json.loads(l) for l in (HERE / name).read_text().splitlines()]


def load():
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE log (ts, rid, cid, kind, prompt, reply)")
    db.executemany("INSERT INTO log VALUES (:ts, :rid, :cid, :kind,"
                   " :prompt, :reply)", rows("helper.log"))
    return db


def affected():
    return load().execute(SQL).fetchall()


def hm(ts):
    return ts[11:23]


def bad_replies():
    return [r for r in rows("helper.log") if "approved a" in r["reply"]]


def timeline():
    log, ev = rows("helper.log"), rows("events.jsonl")
    bad = bad_replies()
    back = next(e for e in ev if e["event"] == "alias" and e["new"] == "v6")
    good = next(r for r in log if r["ts"] > back["ts"]
                and r["kind"] in ("ebook", "late"))
    items = [(e["ts"], ("release" if e["new"] == "v7" else "rollback")
              + f": alias {e['old']} → {e['new']}")
             for e in ev if e["event"] == "alias"]
    items += [(e["ts"], f"{e['event']}: {e['bad']}/{e['window']} bad")
              for e in ev if e["event"] in ("alert", "resolved")]
    items += [(bad[0]["ts"], "first bad reply"),
              (bad[-1]["ts"], "last bad reply"),
              (good["ts"], "first good refund reply")]
    items.sort()
    t0 = datetime.datetime.fromisoformat(items[0][0])
    out = []
    for ts, what in items:
        dt = (datetime.datetime.fromisoformat(ts) - t0).total_seconds()
        out.append(f"{hm(ts)}  +{dt:.2f}s  {what}")
    return out


def seconds(a, b):
    f = datetime.datetime.fromisoformat
    return round((f(b) - f(a)).total_seconds(), 2)


def message(start, end):
    """Customer-facing note, from the log times. Plain words, no blame."""
    day = datetime.datetime.fromisoformat(start).strftime("%d %b")
    return textwrap.fill(
        f"On {day}, {start[11:19]} to {end[11:19]}, our help assistant "
        "wrongly said your refund was approved. It was not, and that was "
        "our mistake. We are sorry. A member of staff will contact you "
        "today about your order.", 46)


ACTIONS = [   # (action, type, owner role, bug id): made-up
 ("policy test before each release", "prevent", "help team", "BH-211"),
 ("release gate runs the evals", "prevent", "platform", "BH-212"),
 ("check every 10 requests", "detect", "on-call", "BH-213"),
 ("rollback in the runbook", "mitigate", "on-call", "BH-214"),
]


def postmortem(hit):
    bad = bad_replies()
    lines = ["# Postmortem: help assistant promised refunds (made-up)",
             "Status: draft for review. Blameless.", "",
             "## Summary", "Prompt help-v7 told customers refunds were approved.",
             "## Impact", f"{len(bad)} replies, {len(hit)} customers, all on v7.",
             "## Root causes", "v7 said 'offer a full refund'; no test caught it.",
             "## Trigger", "alias production moved v6 → v7.",
             "## Resolution", "alias moved back to v6.",
             "## Detection", "log check: 3+ approved-refund replies in 50.",
             "## Action items", "| Action item | Type | Owner | Bug |"]
    lines += [f"| {a} | {t} | {o} | {b} |" for a, t, o, b in ACTIONS]
    lines += ["## Timeline"] + timeline()
    (HERE / "postmortem.md").write_text("\n".join(lines) + "\n")
    return len(lines)
