"""Write replies_ep05.json: the stub's hand-written "example replies" (Capstone #5).

No model wrote these. Each reply copies the invoice as printed (from testset/truth.json, so a supplier's
own sum error stays in), the way a careful reader would. Three replies carry a realistic, labelled
mistake so the checks have something to catch; each is listed in "mistakes".
"""
import copy, json, pathlib

HERE = pathlib.Path(__file__).resolve().parent
truth = json.loads((HERE.parent / "testset" / "truth.json").read_text())
replies = {t["file"]: copy.deepcopy(t["fields"]) for t in truth}
mistakes = {}


def mistake(name, why, change):
    change(replies[name])
    mistakes[name] = why


def gbp_text(r):   # amounts copied with the pound sign and comma, as printed on layout C
    for k in ("net_total", "vat_total", "total"):
        r[k] = "£" + f"{float(r[k]):,.2f}"


mistake("inv03.pdf", "totals sent as text with £ and a comma, e.g. total £1,157.09", gbp_text)
mistake("inv11.pdf", "line 2 quantity 16 read as 15 (tilted, noisy scan)", lambda r: r["lines"][1].update(quantity=15))
mistake("inv24.pdf", "date 18 Nov 2026 read as 2026-11-16 (8 read as 6)", lambda r: r.update(invoice_date="2026-11-16"))
json.dump({"label": "example replies, hand-written; no model wrote these", "mistakes": mistakes, "replies": replies},
          open(HERE / "replies_ep05.json", "w"), indent=1, ensure_ascii=False)
print(len(replies), "example replies,", len(mistakes), "with a labelled mistake")
