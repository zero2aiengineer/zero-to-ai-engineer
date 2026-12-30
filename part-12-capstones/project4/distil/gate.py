"""Release gate (episode 12; Part 5 #23, Capstone #6): exit 1 if any target is missed, so nothing ships on a
bad run. Reads results/eval.json (python -m distil.evaluate) and the targets in plan/.

  python -m distil.gate [--targets plan|v2] [--ship] v1|v2
  plan: plan/metrics.yaml as episode 10 wrote it, plus new_accuracy (same rule as test, added in episode 12)
  v2:   plan/metrics_v2.yaml (CHANGELOG.md): fallback judged by the low end of its 95% Wilson interval
  --ship: if the gate passes, copy that version into models/ (the files the service loads)
Fallback is checked on every set; cost uses the new set's fallback (the closest thing to live traffic here)."""
import json, math, shutil, sys
from .data import PROJECT
from .plan import load
from . import cost

def wilson(k, n, z=1.96):
    """95% Wilson score interval for k out of n (Part 5)."""
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return round(c - h, 3), round(c + h, 3)

def share_today(fallback):
    t = json.loads((PROJECT / "results" / "baseline.json").read_text())["tokens_estimate"]
    return cost.planned(t["in_mean"], t["out_mean"], fallback) / cost.today(t["in_mean"], t["out_mean"])

def checks(e, large, T):
    rows = []
    for s in ("test", "hard", "new"):
        rule = T.get(f"{s}_accuracy", T["test_accuracy"])["min_vs_large"]
        gap = (e[s]["right"] - large[s]["right"]) / e[s]["n"]
        rows.append((f"{s}_accuracy", f"{e[s]['right']}/{e[s]['n']} vs {large[s]['right']}", f"gap >= {rule}",
                     gap >= rule - 1e-9))
    inv = sum(e[s]["invalid"] for s in ("test", "hard", "new"))
    rows.append(("invalid_labels", inv, f"<= {T['invalid_labels']['max']}", inv <= T["invalid_labels"]["max"]))
    p = e["latency_ms"]["small"]["p95"]
    rows.append(("p95_latency_ms", p, f"<= {T['p95_latency_ms']['max']}", p <= T["p95_latency_ms"]["max"]))
    F, wl = T["fallback_rate"], T["fallback_rate"].get("judge") == "wilson_low"
    for s in ("test", "hard", "new"):
        k, n = e[s]["large"] + e[s]["human"], e[s]["n"]
        v = wilson(k, n)[0] if wl else round(k / n, 3)
        rows.append((f"fallback_{s}", f"{k}/{n}" + (f" low {v}" if wl else f" = {v}"), f"<= {F['max']}", v <= F["max"]))
    C = T["monthly_cost"]; k, n = e["new"]["large"] + e["new"]["human"], e["new"]["n"]
    f = wilson(k, n)[0] if C.get("fallback") == "wilson_low" else k / n
    sh = round(share_today(f), 3)
    rows.append(("monthly_cost", f"{sh} of today", f"<= {C['max_share_of_today']}", sh <= C["max_share_of_today"]))
    return rows

def verdict(ver, T="plan"):
    """The failed checks for one version, without printing (empty list = would ship)."""
    ev = json.loads((PROJECT / "results" / "eval.json").read_text())
    targets = load("metrics.yaml") if T == "plan" else load("metrics_v2.yaml")
    return [k for k, *_, ok in checks(ev[ver], ev["large_only"], targets) if not ok]

def main(argv):
    T, ship = "plan", "--ship" in argv
    argv = [a for a in argv if a != "--ship"]
    if argv[:1] == ["--targets"]: T, argv = argv[1], argv[2:]
    ver = argv[0]
    ev = json.loads((PROJECT / "results" / "eval.json").read_text())
    targets = load("metrics.yaml") if T == "plan" else load("metrics_v2.yaml")
    print(f"== gate: {ver}, targets {T}")
    rows = checks(ev[ver], ev["large_only"], targets)
    for k, v, goal, ok in rows: print(f"  {'PASS' if ok else 'FAIL'}  {k:<15} {str(v):<22} {goal}")
    failed = [k for k, *_, ok in rows if not ok]
    print("RELEASE: BLOCKED" if failed else "RELEASE: OK", f"({len(failed)} failed)")
    if ship and not failed:
        for f in ("router.json", "router_a_head.pt"): shutil.copy(PROJECT / "models" / ver / f, PROJECT / "models" / f)
        print(f"shipped {ver} → models/")
    return 1 if failed else 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
