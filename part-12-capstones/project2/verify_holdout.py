"""Check the held-out labels before trusting them (same checks as verify_testset.py, episode 4).

1. Every text PDF is re-read with pypdf; every truth value, in the form printed, must be in the text.
2. Every scan must give no text from pypdf and hold exactly one page image.
3. Every truth record must pass the Invoice schema, and the rules (plus the notes) must flag exactly
   the planted invoices.
"""
import json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from pypdf import PdfReader
from schema import Invoice, problems
from verify_testset import printed_values

TRUTH_DIR = HERE / (sys.argv[1] if len(sys.argv) > 1 else "holdout")   # or: fresh
TRUTH = json.loads((HERE / (sys.argv[1] if len(sys.argv) > 1 else "holdout") / "truth.json").read_text())


def verify():
    r = {"text_pdfs": 0, "values_checked": 0, "values_missing": [], "scans": 0, "scans_with_text": [],
         "schema_errors": [], "flagged": [], "planted": []}
    seen = set()
    for t in TRUTH:
        page = PdfReader(TRUTH_DIR / t["file"]).pages[0]
        text = page.extract_text() or ""
        if t["kind"] == "text":
            r["text_pdfs"] += 1
            for v in printed_values(t):
                r["values_checked"] += 1
                if v not in text:
                    r["values_missing"].append((t["file"], v))
        else:
            r["scans"] += 1
            if text.strip() or len(page.images) != 1:
                r["scans_with_text"].append(t["file"])
        try:
            inv = Invoice.model_validate(t["fields"])
        except Exception as e:
            r["schema_errors"].append((t["file"], str(e)[:80])); continue
        bad = problems(inv, seen)
        seen.add((inv.supplier, inv.invoice_number))
        if t["note"]:
            bad.append("instruction-like text")
        if bad:
            r["flagged"].append(t["file"])
        if t["should_review"]:
            r["planted"].append(t["file"])
    r["labels_agree"] = r["flagged"] == r["planted"]
    return r


if __name__ == "__main__":
    print(json.dumps(verify(), indent=1))
