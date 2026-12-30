"""Score a batch run against truth.json and the plan's targets (episode 4). Writes scores.json.

Real output on made-up data. Field accuracy on the model route counts hand-written example replies from
the local stub: it tests the plumbing and the checks, not a model. Times are local, one machine.
"""
import json, os, pathlib, sys
from collections import defaultdict
from decimal import InvalidOperation
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from baseline import norm
from plan import check_targets
from schema import FIELDS

DOCS = os.environ.get("DOCS", "testset")      # episode 6: DOCS=holdout scores the held-out batch
TRUTH = {t["file"]: t for t in json.loads((HERE / DOCS / "truth.json").read_text())}


def same(f, got, want):
    try:
        return norm(f, got) == norm(f, want)
    except (InvalidOperation, KeyError, TypeError, ValueError):
        return False


def med(xs):
    return round(xs[len(xs) // 2] if len(xs) % 2 else (xs[len(xs) // 2 - 1] + xs[len(xs) // 2]) / 2, 1)


def score(results, wall, stub_log=None):
    by = defaultdict(list)
    rows = []
    for r in results:
        t = TRUTH[r["file"]]
        right = {f: same(f, r["fields"].get(f), t["fields"][f]) for f in FIELDS}
        route = "model" if "model" in r["route"] else "rules"
        for ok in right.values():
            by["all"].append(ok); by[r["kind"]].append(ok); by[route].append(ok)
        rows.append(dict(file=r["file"], kind=r["kind"], route=r["route"], decision=r["decision"],
                         wrong=[f for f, ok in right.items() if not ok], planted=t["planted"]))
    acc = lambda k: round(sum(by[k]) / len(by[k]), 3) if by[k] else None
    accepted = [x for x in rows if x["decision"] == "accept"]
    calls = [r for r in results if r["usage"]]
    usd = sum(r["usd"] for r in results)
    s = {
        "field_accuracy": {k: acc(k) for k in ("all", "text", "scan")},
        "field_accuracy_by_route": {k: acc(k) for k in ("rules", "model")},
        "fields_right": f"{sum(by['all'])}/{len(by['all'])}",
        "routes": {k: sum(r["route"] == k for r in results) for k in sorted({r["route"] for r in results})},
        "accepted": len(accepted),
        "reviewed": len(rows) - len(accepted),
        "review_rate": round((len(rows) - len(accepted)) / len(rows), 3),
        "accepted_but_wrong": sum(bool(x["wrong"]) for x in accepted),
        "accepted_but_wrong_files": [x["file"] for x in accepted if x["wrong"]],
        "planted_caught": sum(x["decision"] == "review" for x in rows if x["planted"]),
        "planted_total": sum(bool(x["planted"]) for x in rows),
        "model_calls_ok": len(calls),
        "http_requests": len(stub_log) if stub_log is not None else None,
        "retries": sum(r["retries"] for r in results),
        "gave_up": [r["file"] for r in results if r["error"]],
        "usd_total": round(usd, 6),
        "usd_per_doc": round(usd / len(results), 6),
        "usd_per_model_call": round(usd / len(calls), 6) if calls else 0.0,
        "median_ms": {k: med(sorted(r["ms"]["total"] for r in results if r["kind"] == k)) for k in ("text", "scan")},
        "wall_s": round(wall, 2),
        "docs_per_minute": round(len(results) / wall * 60, 1),
    }
    s["targets"] = {k: [v, goal, met] for k, (v, goal, met) in check_targets(s).items()}
    return s, rows


if __name__ == "__main__":
    out = pathlib.Path(os.environ.get("OUT_DIR", HERE))
    res = json.loads((out / "results.json").read_text())
    meta = json.loads((out / "batch_meta.json").read_text())
    s, rows = score(res, meta["wall_s"], meta.get("stub_log"))
    (out / "scores.json").write_text(json.dumps(s, indent=1))
    print(json.dumps(s, indent=1))
