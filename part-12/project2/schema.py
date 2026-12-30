"""Target schema for one supplier invoice (Capstone #4, the plan).

Every amount is GBP for a made-up UK bookshop; money is Decimal, never float.
Field list follows what a full VAT invoice must show (GOV.UK VAT Notice 700, 16.3.1,
checked 2026-12-26), cut down to what the bookkeeper needs to pay and record it.
Education, not legal or tax advice.
"""
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

Money = Annotated[Decimal, Field(ge=0, max_digits=10, decimal_places=2)]


class LineItem(BaseModel):
    model_config = ConfigDict(extra="forbid")
    description: str = Field(min_length=1)
    quantity: int = Field(gt=0)
    unit_price: Money
    vat_rate: Literal[0, 20]          # per cent: printed books 0, stationery 20
    amount: Money                     # net, excluding VAT


class Invoice(BaseModel):
    model_config = ConfigDict(extra="forbid")
    supplier: str = Field(min_length=1)
    invoice_number: str = Field(min_length=1)
    invoice_date: date
    currency: str = Field(pattern=r"^[A-Z]{3}$")   # ISO 4217 code; we pay in GBP
    lines: list[LineItem] = Field(min_length=1)
    net_total: Money
    vat_total: Money
    total: Money


FIELDS = ["supplier", "invoice_number", "invoice_date", "currency",
          "lines", "net_total", "vat_total", "total"]

PENNY = Decimal("0.01")


def vat_due(lines):
    """VAT on the standard-rated lines, rounded to the penny."""
    v = sum((l.amount * l.vat_rate / 100 for l in lines), Decimal("0"))
    return v.quantize(PENNY, rounding=ROUND_HALF_UP)


def problems(inv: Invoice, seen=frozenset()):
    """Business rules from the plan. An empty list means the numbers hang together.
    Episode 5 uses these to route a document to the bookkeeper."""
    out = []
    for i, l in enumerate(inv.lines, 1):
        if l.quantity * l.unit_price != l.amount:
            out.append(f"line {i}: qty x unit != amount")
    if sum((l.amount for l in inv.lines), Decimal("0")) != inv.net_total:
        out.append("lines do not add up to net")
    if vat_due(inv.lines) != inv.vat_total:
        out.append("VAT does not match the rates")
    if inv.net_total + inv.vat_total != inv.total:
        out.append("net + VAT != total")
    if inv.currency != "GBP":
        out.append(f"currency {inv.currency}, we pay GBP")
    if (inv.supplier, inv.invoice_number) in seen:
        out.append("invoice number seen before")
    return out
