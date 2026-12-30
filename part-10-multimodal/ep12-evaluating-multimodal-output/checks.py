"""Checks that need no labels, and routing to a person (See and Hear #12).

The checks only use the reply itself, our order list and today's date. The
labels (truth.json) are used only afterwards, to count what the checks caught.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fields import FIELDS, NORM, normalised, truth_fields, model_fields, ocr_fields
from sklearn.metrics import confusion_matrix

TODAY = "2026-12-24"                                    # the shop's 'today' (shared/shop.py)
ORDERS = {o["id"] for o in json.load(open(sys.argv[1] if len(sys.argv) > 1 else "orders_ep12.json"))}


def problems(r):
    out = []
    parts = sum(i["line_gbp"] for i in r["items"])
    parts = round(parts + r["postage_gbp"], 2)
    if parts != round(r["total_gbp"], 2):
        out.append("total does not add up")
    if r["order_id"] not in ORDERS:
        out.append("no such order")
    if r["date"] > TODAY:  # "2026-12-24"
        out.append("date in the future")
    return out


def disagree(m, o):        # the two readers differ on a field OCR did read
    M, O = model_fields(m), ocr_fields(o)
    return [f for f in ["merchant", "date", "order_id", "total"]
            if O[f] is not None and NORM[f](O[f]) is not None and NORM[f](O[f]) != NORM[f](M[f])]


def to_person(m, o):
    return bool(problems(m)          # a check fails
                or disagree(m, o)    # readers differ
                or o["conf"] < 80)   # OCR unsure


if __name__ == "__main__":
    truth = json.load(open("truth.json"))
    model = json.load(open("model_out.json"))
    ocr = json.load(open("ocr_out.json"))
    wrong, flag, route = [], [], []
    for n, t in truth.items():
        T, P = truth_fields(t), model_fields(model[n])
        w = not all(normalised(f, P[f], T[f]) for f in FIELDS)
        p = problems(model[n])
        d = disagree(model[n], ocr[n])
        low = ocr[n]["conf"] < 80
        wrong.append(w); flag.append(bool(p)); route.append(to_person(model[n], ocr[n]))
        if w or p or d or low:
            print(f"{n} wrong={w!s:<5} checks={p} disagree={d} ocr_conf={ocr[n]['conf']}")
    print("receipts with a wrong field:", sum(wrong))
    print("flagged by checks:", sum(flag))
    print("checks confusion (rows truth ok/wrong, cols passed/flagged):")
    print(confusion_matrix(wrong, flag))
    print("routed to a person (checks, disagreement or OCR confidence < 80):", sum(route))
    print(confusion_matrix(wrong, route))
    print("routed:", [n for n, r in zip(truth, route) if r])
