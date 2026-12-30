"""Check the labels before trusting them.

1. Every text PDF is re-read with pypdf; every truth value, in the form printed, must be in the text.
2. Every scan must give no text from pypdf and hold exactly one page image.
3. Every truth record must pass the Invoice schema, and the plan's rules must flag exactly
   the planted invoices (the instruction-like note is found in the text instead).
"""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from decimal import Decimal
from pypdf import PdfReader
from make_invoices import money
from schema import Invoice, problems

HERE = pathlib.Path(__file__).parent
TRUTH = json.loads((HERE / "testset" / "truth.json").read_text())


def printed_values(t):
    f, c, cur = t["fields"], t["layout"], t["fields"]["currency"]
    vals = [f["supplier"], f["invoice_number"], t["date_printed"]]
    for l in f["lines"]:
        vals += [l["description"], str(l["quantity"]), money(Decimal(l["unit_price"]), c, cur),
                 money(Decimal(l["amount"]), c, cur)]
    vals += [money(Decimal(f[k]), c, cur) for k in ("net_total", "vat_total", "total")]
    return vals


def verify():
    report = {"text_pdfs": 0, "values_checked": 0, "values_missing": [], "scans": 0, "scans_with_text": [],
              "schema_errors": [], "flagged": [], "planted": []}
    seen = set()
    for t in TRUTH:
        page = PdfReader(HERE / "testset" / t["file"]).pages[0]
        text = page.extract_text() or ""
        if t["kind"] == "text":
            report["text_pdfs"] += 1
            for v in printed_values(t):
                report["values_checked"] += 1
                if v not in text:
                    report["values_missing"].append((t["file"], v))
        else:
            report["scans"] += 1
            if text.strip() or len(page.images) != 1:
                report["scans_with_text"].append(t["file"])
        try:
            inv = Invoice.model_validate(t["fields"])
        except Exception as e:
            report["schema_errors"].append((t["file"], str(e)[:80])); continue
        bad = problems(inv, seen)
        seen.add((inv.supplier, inv.invoice_number))
        if t["note"] and t["note"] in text:
            bad.append("instruction-like text")
        if bad:
            report["flagged"].append(t["file"])
        if t["should_review"]:
            report["planted"].append(t["file"])
    report["labels_agree"] = report["flagged"] == report["planted"]
    return report


if __name__ == "__main__":
    r = verify()
    print(json.dumps({k: v for k, v in r.items()}, indent=1))
