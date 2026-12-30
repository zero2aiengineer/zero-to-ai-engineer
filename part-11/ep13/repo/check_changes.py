"""Pre-commit check: a changed prompt or MODEL needs a change-log entry with a
reason, a passing gate run for exactly that version, and an approver who is
allowed to approve and is not the author. Exit 1 blocks the commit."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import gov

def problems():
    out, ok = [], []
    log = gov.changes()
    for what, now in gov.current().items():
        e = next((x for x in reversed(log) if x["what"] == what), None)
        if not e or e["new"] != now:
            out.append(f"{what} is now {now}: no log entry"); continue
        for k in ("reason", "eval", "approver"):
            if not e.get(k): out.append(f"{e['id']}: no {k}")
        if e.get("approver") and not gov.may_approve(e["approver"], e["author"]):
            out.append(f"{e['id']}: {e['approver']} may not approve")
        g = gov.gate_record(e.get("eval") or "-")
        if not g or g["result"] != "PASS" or g[what] != now:
            out.append(f"{e['id']}: no PASS gate for this {what}")
        ok.append(f"{what} {e['id']}")
    return out, ok

if __name__ == "__main__":
    bad, ok = problems()
    for p in bad: print("FAIL", p)
    if bad:
        print(f"BLOCKED: {len(bad)} problem(s). Commit stopped.")
        sys.exit(1)
    print("ok: logged and approved: " + ", ".join(ok))
