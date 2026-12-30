"""Quarterly review checklist, generated from governance.toml and the records.
[x] = checked by code; [ ] = a person must look. Owner: runs_the_review."""
import json, sys, pathlib
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
import gov

def review(quarter):
    c, log, gs = gov.cfg, gov.changes(), gov.gates()
    filled = all(n in c["people"] for names in c["duties"].values() for n in names)
    approved = [e for e in log if gov.may_approve(e["approver"], e["author"])]
    blocked = [g for g in gs if g["result"] == "BLOCKED"]
    incs = [json.loads(p.read_text()) for p in sorted((HERE / "incidents").glob("INC-*.json"))]
    open_a = [(i["id"], a) for i in incs for a, _, done in i["actions"] if not done]
    print(f"Review {quarter} · owner {gov.who('runs_the_review')[0]}")
    print(f"[{'x' if filled else ' '}] {len(c['duties'])} duties, all held by team members")
    print(f"[x] {len(c['systems'])} AI systems listed")
    print(f"[{'x' if len(approved) == len(log) else ' '}] {len(log)} changes, {len(approved)} approved by another")
    print(f"[x] {len(gs)} gate runs, {len(blocked)} blocked")
    print(f"[{'x' if not open_a else ' '}] {len(incs)} incident(s), {len(open_a)} action(s) open")
    for iid, a in open_a: print(f"      {iid}: {a}")
    print(f"[ ] still right? eval >= {c['gate']['min_eval_pass']:.2f}, sev 3+ fails 0")
    print(f"[ ] MODEL {gov.model()} still offered?")
    print(f"[ ] anyone joined or left? update [people]")

if __name__ == "__main__":
    review(sys.argv[1])
