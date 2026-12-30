"""See and Hear #3: send a PDF and a chart to the Messages API, ask for fields,
check the numbers in code. Runs against the local stub (stub.py): run.sh sets
ANTHROPIC_BASE_URL=http://127.0.0.1:8103 and a placeholder key.
MODEL: pick a current model ID from the provider's models page.
Keys live in environment variables, never in code."""
import base64, csv, json, os
from decimal import Decimal
import anthropic
from pydantic import BaseModel, model_validator

MODEL = os.environ["MODEL"]
client = anthropic.Anthropic()          # key from env

def b64(path):
    return base64.standard_b64encode(open(path, "rb").read()).decode()

def pdf_block(path):
    return {"type": "document", "source": {
        "type": "base64",
        "media_type": "application/pdf",
        "data": b64(path)}}

def image_block(path):
    return {"type": "image", "source": {
        "type": "base64",
        "media_type": "image/png",
        "data": b64(path)}}

def ask(block, prompt):
    msg = {"role": "user", "content": [block, {"type": "text", "text": prompt}]}
    r = client.messages.create(model=MODEL, max_tokens=1024, messages=[msg])
    return r.content[0].text

PROMPT = ("Return only JSON: supplier, invoice_number, total and lines "
          "(title, qty, unit, amount). Copy numbers exactly as printed.")

class Line(BaseModel):
    title: str
    qty: int
    unit: Decimal
    amount: Decimal

def problems(lines, total):
    out = [f"{l.title}: {l.qty} x {l.unit} is {l.qty * l.unit}, not {l.amount}"
           for l in lines if l.qty * l.unit != l.amount]
    s = sum(l.amount for l in lines)
    if s != total:
        out.append(f"lines add to {s}, total says {total}")
    return out

class Invoice(BaseModel):
    supplier: str
    invoice_number: str
    lines: list[Line]
    total: Decimal

    @model_validator(mode="after")
    def adds_up(self):
        p = problems(self.lines, self.total)
        if p: raise ValueError("; ".join(p))
        return self

def extract_invoice(path):
    return Invoice.model_validate_json(ask(pdf_block(path), PROMPT))

def why_not(path):
    """The problems list for an invoice that fails the check, else []."""
    data = json.loads(ask(pdf_block(path), PROMPT))
    return problems([Line(**l) for l in data["lines"]], Decimal(data["total"]))

CHART_PROMPT = "Read each bar. Return only JSON: {series: [5 numbers]}."

def read_chart(path):
    return json.loads(ask(image_block(path), CHART_PROMPT))

def check_chart(reply, csv_path):
    rows = list(csv.DictReader(open(csv_path)))
    return [(k, r["week"], reply[k][i], int(r[k]))
        for k in reply for i, r in enumerate(rows)
        if reply[k][i] != int(r[k])]
