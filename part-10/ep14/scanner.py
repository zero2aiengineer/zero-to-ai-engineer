"""The receipt scanner (See and Hear #14): OCR first, a vision model only when checks fail.

Route for each receipt:
  1. tesseract (free, local)        -> parse -> validate -> check
  2. Apple Vision OCR (free, local) -> parse -> validate -> check
  3. vision model (paid in real life; here a local stub, example replies)
  4. still failing -> human-review queue
"""
import base64, json, os, re, subprocess, sys, time
from datetime import date
from decimal import Decimal
from typing import Annotated
import anthropic
from pydantic import BaseModel, Field, ValidationError

HERE = os.path.dirname(os.path.abspath(__file__))
SHARED = os.environ["SHARED"]
ORDERS = {o["id"]: o for o in json.load(open(os.path.join(SHARED, "orders.json")))}
GBP = Annotated[Decimal,
                Field(ge=0, decimal_places=2)]


class Item(BaseModel):
    title: str = Field(min_length=1)
    price: GBP


class Receipt(BaseModel):
    order_id: str = Field(pattern=r"^BK-\d{4}$")
    date: date
    items: list[Item] = Field(min_length=1)
    subtotal: GBP
    postage: GBP
    total: GBP


PRICE = re.compile(r"^(.*?)\s+(\d+\.\d{2})$")


def parse(text):
    """OCR text -> plain dict of fields (no checking here)."""
    f = {"items": []}
    for line in text.splitlines():
        line = line.strip()
        if m := re.search(r"BK-\d{4}", line): f.setdefault("order_id", m.group())
        if m := re.search(r"\d{4}-\d{2}-\d{2}", line): f.setdefault("date", m.group())
        m = PRICE.match(line)
        if not m or "order_id" not in f: continue
        label, price = m.group(1).lower(), m.group(2)
        if label.startswith("subtotal"): f["subtotal"] = price
        elif label.startswith("postage"): f["postage"] = price
        elif label.startswith("total"): f["total"] = price
        elif label.startswith("paid"): pass
        elif "subtotal" not in f: f["items"].append({"title": m.group(1), "price": price})
    return f


def check(r):
    """Business checks on a validated Receipt. Empty list = all good."""
    bad = []
    if sum(i.price for i in r.items) != r.subtotal: bad.append("items do not add up to subtotal")
    if r.subtotal + r.postage != r.total: bad.append("subtotal + postage is not total")
    o = ORDERS.get(r.order_id)
    if o is None: return bad + ["no such order"]
    if Decimal(str(o["total_gbp"])) != r.total: bad.append("total differs from our order")
    if o["placed"] != r.date.isoformat(): bad.append("date differs from our order")
    return bad


def judge(fields):
    """dict -> (Receipt or None, problems)."""
    try:
        r = Receipt.model_validate(fields)
    except ValidationError as e:
        return None, [f"invalid: {', '.join(str(x['loc'][0]) for x in e.errors())}"]
    return r, check(r)


def tesseract(path):
    return subprocess.run(["tesseract", path, "stdout", "--psm", "6"],
                          capture_output=True, text=True).stdout


def rows(lines):   # Vision gives separate boxes: rebuild rows by height (as in episode 4)
    lines = sorted(lines, key=lambda l: -(l["box"][1] + l["box"][3] / 2))
    out = []
    for l in lines:
        y = l["box"][1] + l["box"][3] / 2
        if out and abs(out[-1][0] - y) < l["box"][3] / 2: out[-1][1].append(l)
        else: out.append([y, [l]])
    return "\n".join(" ".join(x["text"] for x in sorted(r, key=lambda l: l["box"][0])) for _, r in out)


def vision(path):
    out = subprocess.run([os.path.join(HERE, "vision_ocr"), "accurate", path],
                         capture_output=True, text=True).stdout
    return rows(json.loads(out)["lines"])


ASK = ("This is a bookshop receipt. Reply with JSON only: order_id, date (YYYY-MM-DD), "
       "items (list of title, price), subtotal, postage, total. Prices as strings like \"9.99\".")


def ask_model(path):
    client = anthropic.Anthropic()            # key from the environment, never in code
    mt = "image/jpeg" if path.endswith(".jpg") else "image/png"
    image = {"type": "image", "source": {"type": "base64", "media_type": mt,
             "data": base64.b64encode(open(path, "rb").read()).decode()}}
    r = client.messages.create(model=os.environ["MODEL"], max_tokens=400,
        messages=[{"role": "user", "content": [image, {"type": "text", "text": ASK}]}])
    return json.loads(r.content[0].text), r.usage


def scan(path):
    tries = []
    for route, read in [("tesseract", tesseract), ("vision OCR", vision)]:
        t0 = time.perf_counter()
        fields = parse(read(path))
        r, bad = judge(fields)
        tries.append({"route": route, "problems": bad, "ms": round((time.perf_counter() - t0) * 1000)})
        if r and not bad:
            return {"file": path, "status": "ok", "route": route, "fields": r.model_dump(mode="json"), "tries": tries}
    t0 = time.perf_counter()
    fields, usage = ask_model(path)
    r, bad = judge(fields)
    tries.append({"route": "vision model", "problems": bad, "ms": round((time.perf_counter() - t0) * 1000),
                  "usage": {"input_tokens": usage.input_tokens, "output_tokens": usage.output_tokens}})
    out = {"file": path, "route": "vision model", "fields": r.model_dump(mode="json") if r else fields, "tries": tries}
    out["status"] = "ok" if r and not bad else "review"
    return out


if __name__ == "__main__":
    for p in sys.argv[1:]:
        print(json.dumps(scan(p)))
