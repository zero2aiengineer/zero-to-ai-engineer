"""Add a change-log entry for the current prompt or MODEL.
usage: python3 log_change.py prompt|model GATE_ID APPROVER "reason"
       python3 log_change.py --show"""
import json, os, sys, pathlib, datetime
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
import gov

def show():
    for e in gov.changes():
        print(f"{e['id']} {e['what']:6} {e['new'][:15]:15} {e['author']}→{e['approver']} {e['eval']}")

def add(what, gate, approver, reason):
    me = gov.author()
    if not gov.may_approve(approver, me):
        print(f"refused: {approver} may not approve a change by {me}"); return 1
    log = gov.changes()
    e = {"id": f"CH-{len(log) + 1:03d}", "date": os.environ.get("TODAY", str(datetime.date.today())), "what": what,
         "new": gov.current()[what], "author": me, "reason": reason,
         "eval": gate, "approver": approver}
    with open(HERE / "changes.jsonl", "a") as f:
        f.write(json.dumps(e) + "\n")
    print(f"added {e['id']}: {what} {e['new']}, approver {approver}"); return 0

if __name__ == "__main__":
    if sys.argv[1:] == ["--show"]: show()
    else: sys.exit(add(*sys.argv[1:5]))
