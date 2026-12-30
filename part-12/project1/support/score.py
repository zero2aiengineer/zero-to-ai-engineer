"""Run a helper over the eval set and score it against metrics.yaml."""
import json, pathlib, statistics, time
from .pages import PROJECT
from .plan import norm, targets

def run(helper, rows):
    out = []
    for r in rows:
        t0 = time.perf_counter()
        a = helper(r["q"])
        out.append({**r, **a, "secs": time.perf_counter() - t0})
    return out

def score(results, usd_per_1000=0.0):
    ins = [r for r in results if r["kind"] == "in"]
    outs = [r for r in results if r["kind"] == "out"]
    secs = sorted(r["secs"] for r in results)
    p95 = statistics.quantiles(secs, n=100, method="inclusive")[94]
    return {"answer_accuracy": round(sum(norm(r["answer"]) in norm(r["reply"]) for r in ins) / len(ins), 3),
            "citation_accuracy": round(sum(r["cite"] == r["source"] for r in ins) / len(ins), 3),
            "refusal_rate": round(sum(r["cite"] is None for r in outs) / len(outs), 3),
            "p95_latency_ms": round(p95 * 1000, 3),
            "cost_per_1000_usd": usd_per_1000}

def report(s, path=PROJECT / "results" / "baseline.json"):
    t = targets()
    for k, v in s.items():
        goal = t[k]
        ok = v >= goal["min"] if "min" in goal else v <= goal["max"]
        sign = f">= {goal['min']}" if "min" in goal else f"<= {goal['max']}"
        print(f"{k:17} {v:<6} target {sign:7} {'pass' if ok else 'FAIL'}")
    pathlib.Path(path).write_text(json.dumps(s, indent=1) + "\n")
