"""Invoice extractor, episode 20 (the Part 4 mini-project).

Runs against the local stub (stub.py), never a paid API: run.sh sets
ANTHROPIC_BASE_URL to http://127.0.0.1:18943 and a placeholder key.
MODEL: pick a current model ID from the provider's models page.
Keys live in environment variables, never in code.
"""
import os, json, base64
import anthropic
from pydantic import BaseModel, Field

MODEL = os.environ["MODEL"]     # your model ID
client = anthropic.Anthropic()  # key from env
FILES = ["green-farm.txt", "hill-dairy.txt",
         "bean-barn.txt", "rice-co.pdf"]
ASK = "Extract this invoice. Dates as YYYY-MM-DD."


class Line(BaseModel):
    item: str
    qty: int
    unit: float
    amount: float


class Invoice(BaseModel):
    supplier: str
    number: str
    date: str = Field(description="YYYY-MM-DD")
    currency: str
    lines: list[Line]
    total: float


def content(path):
    """A text block for .txt, a document block for .pdf."""
    if path.endswith(".pdf"):
        # data: the file's bytes as base64 text
        with open(path, "rb") as f:
            data = base64.b64encode(f.read()).decode()
        src = {"type": "base64", "data": data,
               "media_type": "application/pdf"}
        return {"type": "document", "source": src}
    with open(path) as f:
        return {"type": "text", "text": f.read()}


def extract(path):
    msg = {"role": "user", "content": [
        content(path),                   # invoice first
        {"type": "text", "text": ASK}]}
    r = client.messages.parse(model=MODEL,
        max_tokens=1000, messages=[msg],
        output_format=Invoice)
    if r.stop_reason != "end_turn":
        raise RuntimeError(r.stop_reason)
    return r.parsed_output


def check(inv):
    """Do the lines add up to the total?"""
    s = round(sum(x.amount for x in inv.lines), 2)
    t = round(inv.total, 2)
    if s != t:
        return f"lines {s:.2f} != total {t:.2f}"
    return "ok"


with open("truth.json") as f:
    TRUTH = json.load(f)        # hand-checked answers
FIELDS = ["supplier", "number", "date",
          "currency", "lines", "total"]


def score(got, want):
    g = got.model_dump()
    return {k: g[k] == want[k] for k in FIELDS}
