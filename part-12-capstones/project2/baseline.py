"""Baseline: no model at all. pypdf text on text PDFs, tesseract on scans, then regex rules.

This is the number episode 5 has to beat. It is deliberately simple: one set of rules
written for the common layouts, the way a first script usually is.
Needs tesseract on the PATH (Homebrew). Writes baseline_results.json and baseline_scores.json.
"""
import io, json, pathlib, re, subprocess, sys, tempfile, time
from collections import defaultdict
from datetime import date, datetime
from decimal import Decimal
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from pypdf import PdfReader
from schema import FIELDS

HERE = pathlib.Path(__file__).parent
TRUTH = json.loads((HERE / "testset" / "truth.json").read_text())
AMT = r"£?([\d,]+\.\d{2})"


def read_text(path):
    """Text layer first; if the page has none it is a scan, so OCR its image."""
    page = PdfReader(path).pages[0]
    text = page.extract_text() or ""
    if text.strip():
        return text, "pypdf"
    img = page.images[0].image
    with tempfile.NamedTemporaryFile(suffix=".png") as f:
        img.save(f.name)
        out = subprocess.run(["tesseract", f.name, "-", "--psm", "6"], capture_output=True, text=True)
    return out.stdout, "tesseract"


def amount(s):
    return str(Decimal(s.replace(",", ""))) if s else None


DATE_RULES = [(r"\b(\d{2})/(\d{2})/(\d{4})\b", "%d/%m/%Y"), (r"\b(\d{4})-(\d{2})-(\d{2})\b", "%Y-%m-%d"),
              (r"\b(\d{1,2}) ([A-Z][a-z]+) (\d{4})\b", "%d %B %Y"), (r"\b(\d{1,2}) ([A-Z][a-z]{2}) (\d{4})\b", "%d %b %Y"),
              (r"\b(\d{2})-([A-Z][a-z]{2})-(\d{4})\b", "%d-%b-%Y")]


def find_date(text):
    for pat, fmt in DATE_RULES:
        for m in re.finditer(pat, text):
            try:
                return datetime.strptime(m.group(0), fmt).date().isoformat()
            except ValueError:
                pass
    return None


def label(text, pattern):
    m = re.search(pattern + r"[^\n\d£]*" + AMT, text, re.I | re.M)
    return amount(m.group(1)) if m else None


def parse(text):
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    supplier = next((l for l in lines if "invoice" not in l.lower()), None)
    m = re.search(r"(?:invoice\s*(?:no\.?|number|ref)?|inv\s*#)\s*[:#]?\s*([A-Z]{2}[A-Z0-9/-]*\d)", text, re.I)
    items = []
    for l in lines:
        r = re.match(r"^(.+?)\s+(\d+)\s+" + AMT + r"\s+(\d+)%\s+" + AMT + r"$", l)
        if r:
            items.append(dict(description=r.group(1), quantity=int(r.group(2)), unit_price=amount(r.group(3)),
                              vat_rate=int(r.group(4)), amount=amount(r.group(5))))
    return dict(supplier=supplier, invoice_number=m.group(1) if m else None, invoice_date=find_date(text),
                currency="EUR" if re.search(r"\bEUR\b|€", text) else "GBP", lines=items,
                net_total=label(text, r"^(?:net total|subtotal|sub-total|goods|net)\b"),
                vat_total=label(text, r"^(?:vat|v\.a\.t\.)(?!\s*reg)(?:\s*@?\s*\d+%)?"),
                total=label(text, r"^(?:total due|amount payable|balance due|grand total|total)\b"))


def norm(field, v):
    if v is None:
        return None
    if field in ("supplier", "invoice_number"):
        return " ".join(str(v).split()).casefold()
    if field == "lines":
        return [(" ".join(l["description"].split()).casefold(), int(l["quantity"]), Decimal(l["unit_price"]),
                 int(l["vat_rate"]), Decimal(l["amount"])) for l in v]
    if field in ("net_total", "vat_total", "total"):
        return Decimal(v)
    return v


def run():
    results, t0 = [], time.perf_counter()
    for t in TRUTH:
        s = time.perf_counter()
        text, how = read_text(HERE / "testset" / t["file"])
        got = parse(text)
        ms = (time.perf_counter() - s) * 1000
        right = {f: norm(f, got[f]) == norm(f, t["fields"][f]) for f in FIELDS}
        results.append(dict(file=t["file"], kind=t["kind"], scan=t["scan"], layout=t["layout"], reader=how,
                            ms=round(ms, 1), got=got, right=right))
    wall = time.perf_counter() - t0
    return results, wall


def score(results, wall):
    by = defaultdict(lambda: defaultdict(list))
    for r in results:
        for f, ok in r["right"].items():
            by[f][r["kind"]].append(ok); by[f]["all"].append(ok)
    acc = lambda xs: round(sum(xs) / len(xs), 3)
    per_field = {f: {k: acc(v) for k, v in d.items()} for f, d in by.items()}
    flat = lambda kind: [ok for r in results if kind in ("all", r["kind"]) for ok in r["right"].values()]
    ms = lambda kind: sorted(r["ms"] for r in results if r["kind"] == kind)
    med = lambda xs: xs[len(xs) // 2] if len(xs) % 2 else (xs[len(xs) // 2 - 1] + xs[len(xs) // 2]) / 2
    return {
        "field_accuracy": {k: acc(flat(k)) for k in ("all", "text", "scan")},
        "fields_right": f"{sum(flat('all'))}/{len(flat('all'))}",
        "per_field": per_field,
        "docs_all_fields_right": {k: sum(all(r["right"].values()) for r in results if k in ("all", r["kind"]))
                                  for k in ("all", "text", "scan")},
        "median_ms": {"text": round(med(ms("text")), 1), "scan": round(med(ms("scan")), 1)},
        "docs_per_minute": round(len(results) / wall * 60, 1),
        "wall_s": round(wall, 2),
        "usd_per_doc": 0.0,
        # the baseline has no checks: every document is accepted as read
        "docs_with_a_wrong_field": sum(not all(r["right"].values()) for r in results),
        "accepted_but_wrong": sum(not all(r["right"].values()) for r in results),
        "planted_caught": 0,
        "planted_total": sum(t["should_review"] for t in TRUTH),
        "review_rate": 0.0,
    }


if __name__ == "__main__":
    res, wall = run()
    sc = score(res, wall)
    (HERE / "baseline_results.json").write_text(json.dumps(res, indent=1, default=str))
    (HERE / "baseline_scores.json").write_text(json.dumps(sc, indent=1))
    print(json.dumps(sc, indent=1))
