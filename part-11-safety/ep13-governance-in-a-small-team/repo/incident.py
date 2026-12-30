"""Incident process from governance.toml: severity levels, a runbook, and a
post-incident note filled in from an incident file. Our own made-up scale."""
import json, sys, pathlib
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
import gov

def levels():
    for k, v in gov.cfg["severity"].items():
        print(f"{k}  {v['what']:28} {v['respond']}")

def runbook(sev):
    v = gov.cfg["severity"][sev]
    lead, backup = gov.who("leads_incidents")[0], gov.who("incident_backup")[0]
    prior = [g for g in gov.gates() if g["result"] == "PASS"][-2]   # the one before live
    print(f"{sev}: {v['what']}")
    print(f"respond in {v['respond']}; lead {lead}, backup {backup}")
    print(f"1. Declare it: severity, lead, time")
    print(f"2. Stop harm: roll back to {prior['id']}, the prior PASS")
    print(f"3. Keep evidence: logs, gate records")
    print(f"4. Tell affected customers plainly")
    print(f"5. Post-incident note within 5 days")

def note(iid):
    i = json.loads((HERE / "incidents" / f"{iid}.json").read_text())
    lead = gov.who("leads_incidents")[0]
    lines = [f"# {i['id']} · {i['sev']} · {i['date']} (made up)",
             f"What: {i['what']}",
             f"Lead: {lead} · found by {i['found_by']}"]
    lines += [f"  {t}  {e}" for t, e in i["timeline"]]
    lines += [f"Cause: {i['cause']}"]
    lines += [f"[{'x' if done else ' '}] {a} ({who})" for a, who, done in i["actions"]]
    lines += ["Blameless: fix the process, not a person."]
    (HERE / "incidents" / f"{iid}.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))

if __name__ == "__main__":
    {"levels": lambda: levels(), "runbook": lambda: runbook(sys.argv[2]),
     "note": lambda: note(sys.argv[2])}[sys.argv[1]]()
