"""Episode 6 evaluation on top of score.py: per-field errors, slices, review-queue precision, error bars.

Reuses Part 5: error analysis (#7), precision and recall (#11), error bars (#16), slicing (#19).
Real output on made-up data. The model route uses hand-written example replies from the local stub, so
field accuracy there tests the plumbing and the checks, not a model.
Usage: OUT_DIR=<run folder> DOCS=holdout python evaluate.py   (writes eval.json next to scores.json)
"""
import json, math, os, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from schema import FIELDS
from score import TRUTH, same


def wilson(k, n, z=1.96):
    """95% Wilson interval for a proportion (NIST e-Handbook 7.2.4.1)."""
    p = k / n
    mid = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z / (1 + z * z / n) * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return round(mid - half, 3), round(mid + half, 3)


def evaluate(results):
    rows = []
    for r in results:
        t = TRUTH[r["file"]]
        wrong = [f for f in FIELDS if not same(f, r["fields"].get(f), t["fields"][f])]
        rows.append(dict(file=r["file"], kind=r["kind"], new=t.get("new_layout", False), decision=r["decision"],
                         wrong=wrong, planted=t["planted"], needs=bool(wrong or t["planted"])))
    n = len(rows)
    per_field = {f: sum(f in x["wrong"] for x in rows) for f in FIELDS}
    reviewed = [x for x in rows if x["decision"] == "review"]
    needed = [x for x in rows if x["needs"]]
    tp = sum(x["needs"] for x in reviewed)

    def acc(sel):
        sel = list(sel)
        return round(1 - sum(len(x["wrong"]) for x in sel) / (len(sel) * len(FIELDS)), 3) if sel else None
    return {
        "documents": n,
        "field_errors": {f: v for f, v in per_field.items()},
        "field_accuracy_by_field": {f: round(1 - v / n, 3) for f, v in per_field.items()},
        "slices": {"text": acc(x for x in rows if x["kind"] == "text"), "scan": acc(x for x in rows if x["kind"] == "scan"),
                   "new layouts": acc(x for x in rows if x["new"]), "old layouts": acc(x for x in rows if not x["new"])},
        "review": {"reviewed": len(reviewed), "really_needed": tp, "precision": round(tp / len(reviewed), 3) if reviewed else None,
                   "needed": len(needed), "recall": round(tp / len(needed), 3) if needed else None,
                   "false_alarms": [x["file"] for x in reviewed if not x["needs"]],
                   "missed": [x["file"] for x in needed if x["decision"] != "review"]},
        "review_rate_95ci": wilson(len(reviewed), n),
    }


if __name__ == "__main__":
    out = pathlib.Path(os.environ.get("OUT_DIR", HERE))
    e = evaluate(json.loads((out / "results.json").read_text()))
    (out / "eval.json").write_text(json.dumps(e, indent=1))
    print(json.dumps(e, indent=1))
