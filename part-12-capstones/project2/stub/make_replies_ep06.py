"""Write replies_ep06.json: the stub's hand-written "example replies" for the held-out and fresh batches (Capstone #6).

No model wrote these. Each reply copies the invoice as printed (from holdout/ and fresh/truth.json, so a
supplier's own sum error stays in). Three carry a realistic, labelled mistake, listed in "mistakes". The two
held-out ones were written before the first held-out run, the fresh one before the first fresh run; nothing
here was changed after seeing results. Fault injections for both batches are in faults_ep06.json.
"""
import copy, json, pathlib

HERE = pathlib.Path(__file__).resolve().parent
truth = json.loads((HERE.parent / "holdout" / "truth.json").read_text())
truth += json.loads((HERE.parent / "fresh" / "truth.json").read_text())      # the second unseen batch
replies = {t["file"]: copy.deepcopy(t["fields"]) for t in truth}
mistakes = {}


def mistake(name, why, change):
    change(replies[name])
    mistakes[name] = why


mistake("h22.pdf", "line 1 quantity read one too high (noisy scan)",
        lambda r: r["lines"][0].update(quantity=r["lines"][0]["quantity"] + 1))
mistake("h29.pdf", "supplier given as the sole trader's own name, Rosa Quill, printed under the shop name",
        lambda r: r.update(supplier="Rosa Quill"))
mistake("f18.pdf", "invoice date day read one too high (tilted, noisy scan)",
        lambda r: r.update(invoice_date=r["invoice_date"][:8] + f"{int(r['invoice_date'][8:]) + 1:02d}"))
json.dump({"label": "example replies, hand-written; no model wrote these", "mistakes": mistakes, "replies": replies},
          open(HERE / "replies_ep06.json", "w"), indent=1, ensure_ascii=False)
print(len(replies), "example replies,", len(mistakes), "with a labelled mistake")
