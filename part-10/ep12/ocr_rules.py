"""Path (a): tesseract OCR, then regex rules pick the fields (See and Hear #12).

Rules return the raw strings they find (e.g. "£38.98", "14/12/2026"); scoring
decides later whether a raw string counts. Also keeps tesseract's mean word
confidence (0-100) from its TSV output. Writes ocr_out.json.
"""
import json, re, subprocess


def tesseract(path):
    text = subprocess.run(["tesseract", path, "stdout", "--psm", "6"],
                          capture_output=True, text=True).stdout
    tsv = subprocess.run(["tesseract", path, "stdout", "--psm", "6", "tsv"],
                         capture_output=True, text=True).stdout.splitlines()[1:]
    confs = [float(r.split("\t")[10]) for r in tsv if r.count("\t") >= 11
             and r.split("\t")[11].strip() and float(r.split("\t")[10]) >= 0]
    return text, round(sum(confs) / len(confs), 1) if confs else 0.0


def find(pattern, text):
    m = re.search(pattern, text, re.M)
    return m.group(1).strip() if m else None


def rules(text):
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    items = [f"{q} x {t.strip()} {a}" for q, t, a in
             re.findall(r"^(\d+) x (.+?)\s+(\d+\.\d\d)$", text, re.M)]
    return {"merchant": lines[0] if lines else None,
            "date": find(r"Date:?\s*(.+)$", text),
            "order_id": find(r"(BK\S\d{4})", text),
            "items": items,
            "postage": find(r"Postage\s+(\S+)$", text),
            "total": find(r"^TOTAL\s+(.+)$", text)}


if __name__ == "__main__":
    out = {}
    for name in json.load(open("truth.json")):
        text, conf = tesseract("receipts/" + name)
        out[name] = dict(rules(text), conf=conf, text=text)
        print(name, conf, {k: v for k, v in out[name].items() if k not in ("text", "conf")})
    json.dump(out, open("ocr_out.json", "w"), indent=1, ensure_ascii=False)
