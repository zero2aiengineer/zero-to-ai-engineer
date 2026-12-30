"""python -m research.gate: the release gate (episode 9). Reads plan/gate.yaml and the results files,
prints one line per check, and exits 1 if ANY target is missed. Nothing here calls a model.
Every number it reads was written by a real run (agent_eval, ship_eval, inject_eval)."""
import hashlib, json, sys, yaml
from .data import PROJECT

PLAN = PROJECT / "plan"


def target_ok(val, t):
    return val >= t["min"] if "min" in t else val <= t["max"]


def main():
    g = yaml.safe_load((PLAN / "gate.yaml").read_text())
    targets = yaml.safe_load((PLAN / "metrics.yaml").read_text())
    lines = []                                           # (check, value, rule, ok)
    for name, path in g["sets"].items():
        s = json.loads((PROJECT / path).read_text())["scores"]
        for k, t in targets.items():
            rule = f"{'min' if 'min' in t else 'max'} {t.get('min', t.get('max'))}"
            if name == "holdout" and k in g.get("holdout_to_model_gate", []):
                lines.append((f"{name} {k}", s[k], rule + " -> model gate", None))
                continue
            lines.append((f"{name} {k}", s[k], rule, target_ok(s[k], t)))
    inj = json.loads((PROJECT / g["injection"]).read_text())["scores"]
    lines.append(("injection tests", f"{inj['passed']}/{inj['cases']}", "all", inj["passed"] == inj["cases"]))
    sha = hashlib.sha256((PROJECT / "research" / "planner.py").read_bytes()).hexdigest()[:16]
    lines.append(("planner unchanged", sha, g["planner_sha256"], sha == g["planner_sha256"]))
    for f in g["packaging"]:
        lines.append((f"file {f}", "found" if (PROJECT / f).exists() else "missing", "found", (PROJECT / f).exists()))
    log = PROJECT / g["logs"]["file"]
    try:
        recs = [json.loads(l) for l in log.read_text().splitlines()]
        good = bool(recs) and all(set(g["logs"]["keys"]) <= set(r) for r in recs)
        val = f"{len(recs)} JSON lines"
    except (OSError, ValueError):
        good, val = False, "missing or not JSON"
    lines.append(("structured logs", val, "all keys", good))
    for c, v, r, ok in lines:
        print(f"{c:<34}{str(v):<20}{r:<26}{'PASS' if ok else 'FAIL' if ok is False else 'HOLD'}")
    miss = [c for c, v, r, ok in lines if ok is False]
    if miss:
        print(f"GATE v{g['version']}: FAIL, {len(miss)} missed: {', '.join(miss)}")
        return 1
    held = [c for c, v, r, ok in lines if ok is None]
    print(f"GATE v{g['version']}: PASS" + (f" (model gate on HOLD: {g['model_gate']})" if held else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
