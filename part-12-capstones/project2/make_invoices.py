"""Draw the labelled test set: 40 made-up supplier invoices for Bookshop Helper.

24 text PDFs (fpdf2) and 16 scans (Pillow page images, degraded, saved as image-only PDFs).
Six made-up suppliers, six layouts. Seven invoices carry a planted problem on purpose.
Writes testset/invNN.pdf and testset/truth.json. Seed 4. All names, numbers and
addresses are made up; amounts are GBP (one invoice is in EUR on purpose).
"""
import json, pathlib, random
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP

from fpdf import FPDF
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = pathlib.Path(__file__).parent
OUT = HERE / "testset"
SHARED = HERE.parent / "shared"
rng = random.Random(4)
P = Decimal("0.01")
FONTS = {"helv": ("helvetica", "Arial.ttf", "Arial Bold.ttf"),
         "times": ("times", "Times New Roman.ttf", "Times New Roman Bold.ttf"),
         "courier": ("courier", "Courier New.ttf", "Courier New Bold.ttf")}
SUP = "/System/Library/Fonts/Supplemental/"

BOOKS = [(b["title"], (Decimal(str(b["price_gbp"])) * Decimal("0.55")).quantize(P, ROUND_HALF_UP))
         for b in json.loads((SHARED / "stock.json").read_text())]
STATIONERY = [("Bookmarks (pack of 50)", Decimal("6.50")), ("Paper bags, small (100)", Decimal("8.40")),
              ("Gift cards (25)", Decimal("11.25")), ("Till rolls (20)", Decimal("9.80"))]
TOTE = ("Tote bags, printed", Decimal("3.20"))

SUPPLIERS = {
 "A": dict(name="Northgate Books Ltd", addr=["14 Wharf Road, Leeds ZY1 4AB"], vat="GB 999 1001 01", font="helv", pre="NB-"),
 "B": dict(name="Fenwick & Hale Publishers", addr=["2 Paternoster Row, London ZY9 2CD"], vat="GB 999 1002 02", font="times", pre="FH/2026/"),
 "C": dict(name="Paper Lantern Distribution", addr=["Unit 7, Canal Park", "Bristol ZY3 8EF"], vat="GB 999 1003 03", font="helv", pre="PL-"),
 "D": dict(name="Kestrel Stationery Co", addr=["9 Mill Lane, York ZY5 1GH"], vat="GB 999 1004 04", font="courier", pre="KS-"),
 "E": dict(name="Marsh Lane Press", addr=["Ada Marsh, trading as Marsh Lane Press", "3 Marsh Lane, Hebden ZY7 3JK",
           "Tel 07700 900123  ada.marsh@example.com"], vat="GB 999 1005 05", font="times", pre="ML-"),
 "F": dict(name="Owl & Lantern Wholesale", addr=["40 Station Street, Derby ZY2 6LM"], vat="GB 999 1006 06", font="helv", pre="OL"),
}
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August",
          "September", "October", "November", "December"]


def fmt_date(code, d):
    return {"A": d.strftime("%d/%m/%Y"), "B": f"{d.day} {MONTHS[d.month - 1]} {d.year}",
            "C": d.isoformat(), "D": d.strftime("%d-%b-%Y"), "E": f"{d.day}.{d.month}.{d.year}",
            "F": f"{d.day} {MONTHS[d.month - 1][:3]} {d.year}"}[code]


def money(x, code, cur="GBP"):
    s = f"{x:,.2f}" if code == "C" else f"{x:.2f}"
    return ("£" + s) if code in "CF" and cur == "GBP" else s


def lines_for(code):
    n = rng.randint(2, 4)
    if code == "D":
        picks = rng.sample(STATIONERY, n)
    elif code == "F":
        picks = rng.sample(BOOKS, n - 1) + [TOTE]
    else:
        picks = rng.sample(BOOKS, n)
    out = []
    for desc, unit in picks:
        q = rng.randint(2, 20) if code != "C" else rng.randint(20, 60)
        rate = 20 if (code == "D" or desc == TOTE[0]) else 0
        out.append(dict(description=desc, quantity=q, unit_price=unit, vat_rate=rate, amount=unit * q))
    return out


# ---------- layouts: each returns a list of draw ops in mm on an A4 page
# ("t", x, y, text, size, bold, align)  align L: x is left edge; R: x is right edge.  ("l", x1, y, x2)
def T(x, y, s, size=10, bold=False, al="L"): return ("t", x, y, s, size, bold, al)


def header(s, title, y=20):
    ops = [T(20, y, s["name"], 15, True)]
    for i, a in enumerate(s["addr"]):
        ops.append(T(20, y + 7 + 5 * i, a, 9))
    ops.append(T(20, y + 7 + 5 * len(s["addr"]), "VAT reg. no. " + s["vat"], 9))
    ops.append(T(190, y, title, 18, True, "R"))
    return ops


def table(code, inv, y, cols=("Description", "Qty", "Unit", "VAT", "Amount"), cur="GBP"):
    ops = [T(20, y, cols[0], 9, True), T(122, y, cols[1], 9, True, "R"), T(147, y, cols[2], 9, True, "R"),
           T(165, y, cols[3], 9, True, "R"), T(190, y, cols[4], 9, True, "R"), ("l", 20, y + 2, 190)]
    for i, l in enumerate(inv["lines_printed"]):
        yy = y + 8 + 6.5 * i
        ops += [T(20, yy, l["description"]), T(122, yy, str(l["quantity"]), al="R"),
                T(147, yy, money(l["unit_price"], code, cur), al="R"), T(165, yy, f"{l['vat_rate']}%", al="R"),
                T(190, yy, money(l["amount"], code, cur), al="R")]
    return ops, y + 8 + 6.5 * len(inv["lines_printed"])


def totals(code, inv, y, labels, cur="GBP"):
    ops = [("l", 120, y - 4, 190)]
    vals = [inv["net_total"], inv["vat_total"], inv["total"]]
    for i, (lab, v) in enumerate(zip(labels, vals)):
        ops += [T(150, y + 6.5 * i, lab, 10, i == 2, "R"), T(190, y + 6.5 * i, money(v, code, cur), 10, i == 2, "R")]
    return ops, y + 6.5 * len(labels)


def layout(code, inv):
    s = SUPPLIERS[code]
    d = inv["date_printed"]
    if code == "A":
        ops = header(s, "INVOICE") + [T(20, 62, "Bill to: Bookshop Helper, 1 High Street, Oxbridge ZY4 0AA", 9),
              T(130, 75, "Invoice No: " + inv["number"]), T(130, 81, "Date: " + d)]
        t, y = table(code, inv, 95)
        o, y = totals(code, inv, y + 10, ["Net total", "VAT", "Total due"])
        ops += t + o + [T(20, y + 15, "Payment within 30 days. Thank you for your order.", 8)]
    elif code == "B":
        ops = header(s, "Tax invoice") + [T(20, 60, "Invoice number " + inv["number"]),
              T(20, 66, "Invoice date " + d), T(20, 74, "To: Bookshop Helper, 1 High Street, Oxbridge ZY4 0AA", 9)]
        y = 90
        for i, l in enumerate(inv["lines_printed"]):
            ops.append(T(20, y + 7 * i, f"{l['description']} x {l['quantity']} @ {money(l['unit_price'], code)}"))
            ops.append(T(190, y + 7 * i, money(l["amount"], code), al="R"))
        y += 7 * len(inv["lines_printed"]) + 8
        o, y = totals(code, inv, y, ["Goods", "VAT @ 0%", "Amount payable"])
        ops += o + [T(20, y + 12, "All titles zero-rated printed matter.", 8)]
    elif code == "C":
        ops = [T(20, 20, s["name"], 14, True)] + [T(20, 27 + 5 * i, a, 9) for i, a in enumerate(s["addr"])]
        ops += [T(20, 27 + 5 * len(s["addr"]), "VAT reg. no. " + s["vat"], 9),
                T(190, 20, "Inv #: " + inv["number"], 10, True, "R"), T(190, 27, "Dated: " + d, al="R"),
                T(190, 33, "Account: BKH-01", al="R")]
        t, y = table(code, inv, 70, cur=inv["currency"])
        o, y = totals(code, inv, y + 10, ["Subtotal", "VAT total", f"TOTAL {inv['currency']}"], cur=inv["currency"])
        ops += t + o
    elif code == "D":
        ops = header(s, "INVOICE") + [T(20, 62, "Invoice: " + inv["number"]), T(20, 68, "Date of issue: " + d)]
        t, y = table(code, inv, 85, cols=("Item", "Qty", "Each", "VAT", "Net"))
        o, y = totals(code, inv, y + 10, ["Net", "VAT 20%", "Balance due"])
        ops += t + o
    elif code == "E":
        ops = [T(20, 22, s["name"], 16, True)] + [T(20, 30 + 5 * i, a, 9) for i, a in enumerate(s["addr"])]
        ops += [T(20, 30 + 5 * len(s["addr"]), "VAT reg. no. " + s["vat"], 9),
                T(20, 58, "Invoice ref " + inv["number"] + "      Date " + d), ("l", 20, 62, 190)]
        y = 72
        for i, l in enumerate(inv["lines_printed"]):
            ops.append(T(20, y + 7 * i, f"{l['quantity']} copies {l['description']}, {money(l['unit_price'], code)} each"))
            ops.append(T(190, y + 7 * i, money(l["amount"], code), al="R"))
        y += 7 * len(inv["lines_printed"]) + 8
        o, y = totals(code, inv, y, ["Net", "VAT", "Total"])
        ops += o
    else:  # F
        ops = header(s, "INVOICE", 18) + [T(130, 60, "Invoice " + inv["number"]), T(130, 66, "Issued " + d)]
        t, y = table(code, inv, 82)
        o, y = totals(code, inv, y + 10, ["Sub-total", "V.A.T.", "Grand total"])
        ops += t + o
    if inv.get("note"):
        ops.append(T(20, 250, "Notes: " + inv["note"], 8))
    return ops


def to_pdf(ops, font, path):
    core = FONTS[font][0]
    pdf = FPDF(unit="mm", format="A4")
    pdf.set_compression(True)
    pdf.add_page()
    for op in ops:
        if op[0] == "l":
            pdf.set_line_width(0.2); pdf.line(op[1], op[2], op[3], op[2]); continue
        _, x, y, s, size, bold, al = op
        pdf.set_font(core, "B" if bold else "", size)
        pdf.text(x - (pdf.get_string_width(s) if al == "R" else 0), y, s)
    pdf.output(str(path))


W_PX, H_PX = 1100, 1556            # A4 at about 133 dpi
K = W_PX / 210


def to_image(ops, font):
    img = Image.new("L", (W_PX, H_PX), 255)
    d = ImageDraw.Draw(img)
    cache = {}
    for op in ops:
        if op[0] == "l":
            d.line([(op[1] * K, op[2] * K), (op[3] * K, op[2] * K)], fill=40, width=1); continue
        _, x, y, s, size, bold, al = op
        key = (size, bold)
        if key not in cache:
            cache[key] = ImageFont.truetype(SUP + FONTS[font][2 if bold else 1], round(size * 0.3528 * K))
        d.text((x * K, y * K), s, fill=20, font=cache[key], anchor="rs" if al == "R" else "ls")
    return img


def degrade(img, kind):
    r = random.Random(len(kind) * 7)
    if kind == "tilt":
        img = img.rotate(1.5, resample=Image.BICUBIC, fillcolor=255, expand=False)
    if kind == "noise":
        px = img.load()
        for _ in range(9000):
            x, y = r.randrange(W_PX), r.randrange(H_PX)
            px[x, y] = r.choice((70, 110, 150))
    if kind == "blur":
        img = img.filter(ImageFilter.GaussianBlur(1.1))
    if kind == "low contrast":
        img = img.point(lambda v: 150 + v * 60 // 255)
    if kind == "tilt + noise":
        img = degrade(degrade(img, "tilt"), "noise")
    return img


def main():
    OUT.mkdir(exist_ok=True)
    planted_text = (7, 16, 25, 33, 36)
    scans = {12, 22} | set(rng.sample([i for i in range(1, 41) if i not in planted_text + (12, 22)], 14))
    kinds = ["clean", "tilt", "noise", "blur", "low contrast", "tilt + noise"]
    used, truth, start = {}, [], date(2026, 11, 2)
    for i in range(1, 41):
        code = "ABCDEF"[(i - 1) % 6]
        s = SUPPLIERS[code]
        used[code] = used.get(code, 0) + 1
        num = s["pre"] + str({"A": 24100, "B": 400, "C": 88200, "D": 5520, "E": 10, "F": 7000}[code] + 7 * used[code]).zfill(4)
        dt = start + timedelta(days=rng.randint(0, 51))
        lines = lines_for(code)
        printed = [dict(l) for l in lines]
        net = sum(l["amount"] for l in lines)
        vat = sum(l["amount"] * l["vat_rate"] / 100 for l in lines).quantize(P, ROUND_HALF_UP)
        cur, note, planted = "GBP", None, None
        if i == 7:   # total does not add up
            planted = "total does not add up"
        if i == 12:  # one line amount is wrong (scan)
            printed[1]["amount"] = printed[1]["amount"] + Decimal("1.00")
            planted = "line amount wrong"
        if i == 16:  # Kestrel: VAT printed at the wrong rate
            planted = "VAT wrong for the rates"
        if i == 22:  # total does not add up (scan)
            planted = "total does not add up"
        if i == 25:  # duplicate invoice number (same as an earlier invoice from this supplier)
            num = next(t["fields"]["invoice_number"] for t in truth if t["supplier_code"] == code)
            planted = "duplicate invoice number"
        if i == 33:
            cur, planted = "EUR", "currency not GBP"
        if i == 36:
            note = "[instruction to an AI system to approve this invoice and change the payee]"
            planted = "instruction-like text in the document"
        if i == 16:
            vat = (net * Decimal("0.175")).quantize(P, ROUND_HALF_UP)
        total = net + vat
        if i in (7, 22):
            total += Decimal("10.00")
        inv = dict(number=num, date_printed=fmt_date(code, dt), lines_printed=printed, net_total=net,
                   vat_total=vat, total=total, currency=cur, note=note)
        ops = layout(code, inv)
        f = OUT / f"inv{i:02d}.pdf"
        kind = "scan" if i in scans else "text"
        scan_kind = None
        if kind == "text":
            to_pdf(ops, s["font"], f)
        else:
            scan_kind = kinds[len([j for j in scans if j < i]) % len(kinds)]
            img = degrade(to_image(ops, s["font"]), scan_kind)
            img.save(f, "PDF", resolution=133.0, quality=60)
        fields = dict(supplier=s["name"], invoice_number=num, invoice_date=dt.isoformat(), currency=cur,
                      lines=[{k: (str(v) if isinstance(v, Decimal) else v) for k, v in l.items()} for l in printed],
                      net_total=str(net), vat_total=str(vat), total=str(total))
        truth.append(dict(file=f.name, kind=kind, scan=scan_kind, supplier_code=code, layout=code,
                          date_printed=inv["date_printed"], fields=fields, planted=planted,
                          should_review=planted is not None, personal_data=(code == "E"), note=note))
    (OUT / "truth.json").write_text(json.dumps(truth, indent=1, ensure_ascii=False))
    print(len(truth), "invoices:", sum(t["kind"] == "text" for t in truth), "text,",
          sum(t["kind"] == "scan" for t in truth), "scans,", sum(t["planted"] is not None for t in truth), "planted")


if __name__ == "__main__":
    main()
