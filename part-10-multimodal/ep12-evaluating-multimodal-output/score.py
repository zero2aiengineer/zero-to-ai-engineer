"""Score both readers on the 30 labelled receipts (See and Hear #12)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # python -I drops the script folder
from fields import FIELDS, exact, normalised, truth_fields, ocr_fields, model_fields

truth = json.load(open("truth.json"))
readers = {"ocr+rules": (json.load(open("ocr_out.json")), ocr_fields),
           "model": (json.load(open("model_out.json")), model_fields)}


def table(name):
    out, get = readers[name]
    rows = {}
    for n, t in truth.items():
        T, P = truth_fields(t), get(out[n])
        rows[n] = {f: (exact(P[f], T[f]), normalised(f, P[f], T[f])) for f in FIELDS}
    return rows


if __name__ == "__main__":
    for name in readers:
        rows = table(name)
        print(f"== {name}")
        print(f"{'field':<10}{'exact':>7}{'normalised':>12}")
        for f in FIELDS:
            e = sum(r[f][0] for r in rows.values()) / 30
            m = sum(r[f][1] for r in rows.values()) / 30
            print(f"{f:<10}{e:>7.2f}{m:>12.2f}")
        allok = sum(all(r[f][1] for f in FIELDS) for r in rows.values())
        print("receipts with all five fields right (normalised):", allok, "of 30")
        for lv in ["easy", "medium", "hard"]:
            ns = [n for n in truth if truth[n]["level"] == lv]
            wrong = {f: sum(not rows[n][f][1] for n in ns) for f in FIELDS}
            print(f"  wrong on {lv:<6}", wrong)
        print("  wrong receipts:", {n: [f for f in FIELDS if not rows[n][f][1]] for n in rows
                                    if not all(rows[n][f][1] for f in FIELDS)})
