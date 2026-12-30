"""Baseline: today's large-model router (the local stub, hand-written EXAMPLE REPLIES) measured on the
same sets the small model will face. Scored against the shop's own labels."""
import json, statistics
from .data import PROJECT, SETS
from . import teacher

def run_all(base_url):
    return {s: [dict(teacher.route(r["text"], base_url), gold=r["label"]) for r in SETS[s]] for s in SETS}

def accuracy(res):
    print(f"{'set':6}{'right':>8}{'acc':>7}{'invalid':>9}")
    out = {}
    for s, rs in res.items():
        k = sum(r["label"] == r["gold"] for r in rs); bad = sum(r["label"] is None for r in rs)
        out[s] = {"right": k, "n": len(rs), "acc": round(k / len(rs), 3), "invalid": bad}
        print(f"{s:6}{k:>4}/{len(rs):<3}{k / len(rs):>7.3f}{bad:>9}")
    return out

def wrong(res, s):
    return [(r["text"][:30], r["gold"], r["label"]) for r in res[s] if r["label"] != r["gold"]]

def teacher_vs_labels(res):
    """Label noise the student would copy: training messages where the teacher disagrees with the shop."""
    rs = res["train"]
    bad = [r for r in rs if r["label"] != r["gold"]]
    return {"train": len(rs), "disagree": len(bad), "invalid": sum(r["label"] is None for r in bad),
            "share": round(len(bad) / len(rs), 3)}

def tokens(res):
    rs = [r for s in res.values() for r in s]
    i, o = [r["in"] for r in rs], [r["out"] for r in rs]
    t = {"messages": len(rs), "in_mean": round(statistics.mean(i), 1), "in_max": max(i),
         "out_mean": round(statistics.mean(o), 1), "out_max": max(o)}
    print(f"{t['messages']} calls  input mean {t['in_mean']}  max {t['in_max']}")
    print(f"output mean {t['out_mean']}  max {t['out_max']}  (estimate)")
    return t

def save(res, acc, tok, noise):
    out = PROJECT / "results"
    out.mkdir(exist_ok=True)
    ms = sorted(r["ms"] for s in res.values() for r in s)
    summary = {"note": "Large model = local stub with hand-written example replies; not a real model.",
               "accuracy": acc, "label_noise_train": noise, "tokens_estimate": tok,
               "wrong": {s: wrong(res, s) for s in res},
               "stub_round_trip_ms_p95_local": round(statistics.quantiles(ms, n=100)[94], 2)}
    (out / "baseline.json").write_text(json.dumps(summary, indent=1) + "\n")
    with (out / "teacher_labels.jsonl").open("w") as f:   # what episode 11 trains on
        for r in res["train"]:
            f.write(json.dumps({"text": r["text"], "teacher": r["label"], "shop": r["gold"]}) + "\n")
    return summary
