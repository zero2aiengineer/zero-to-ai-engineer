"""The nightly drift job (Production #22): re-run the eval set against the
live helper, record the model id it reports and any stale help pages, and
alert on anything that changed since the previous night."""
import json, sqlite3
from client import ask
from drift import stale_pages

HIST = "history.db"


def run_cases(path):
    cases = [json.loads(l) for l in open(path)]
    failed, models = [], set()
    for c in cases:
        r = ask(c["question"])
        models.add(r["model"])
        if c["must_include"] not in r["reply"]:
            failed.append(c["id"])
    return len(cases) - len(failed), len(cases), failed, sorted(models)


def night(date, cases, pinned, index):
    ok, n, failed, models = run_cases(cases)
    stale = stale_pages(index, "help_v2", as_of=date)
    db = sqlite3.connect(HIST)
    db.execute("CREATE TABLE IF NOT EXISTS nights (night TEXT,"
               " ok INT, n INT, failed TEXT, models TEXT, stale TEXT)")
    prev = db.execute("SELECT failed FROM nights ORDER BY night DESC"
                      " LIMIT 1").fetchone()
    db.execute("INSERT INTO nights VALUES (?,?,?,?,?,?)", (date, ok, n,
               json.dumps(failed), json.dumps(models), json.dumps(stale)))
    db.commit()
    alerts = []
    new = sorted(set(failed) - set(json.loads(prev[0]) if prev else []))
    if new:
        alerts.append(f"newly failing: {new}")
    if models != [pinned]:
        alerts.append(f"model {models} not pinned {pinned}")
    if stale:
        alerts.append(f"stale pages: {stale}")
    print(f"{date}: {ok}/{n} passed")
    for a in alerts:
        print("ALERT", a)


def history():
    db = sqlite3.connect(HIST)
    for row in db.execute("SELECT night, ok || '/' || n, failed FROM nights"):
        print(*row)
