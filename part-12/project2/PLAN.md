# Project 2: supplier-invoice extraction for Bookshop Helper — the plan

Capstone #4 (Part 12, episode 4). Episode 5 builds this; episode 6 evaluates and ships it.
Everything here is made up and small: the shop, the suppliers, the invoices, the volumes and the prices.
Bookshop Helper is a made-up UK shop, so every shop amount is **GBP**. Cost maths uses **made-up USD prices**
(USD 1.80 per million input tokens, USD 9.00 per million output tokens); check the provider's pricing page.
Education, not legal or tax advice.

The plan as data lives in `plan.py` (users, targets, budget, risks); the target schema in `schema.py`.
Numbers below are real output of `run.sh` on one Mac (local, one machine).

## 1. Problem and users

**Problem.** About 60 supplier invoices a week arrive as PDFs (made-up figure). Some have a text layer, some are
scans. The bookkeeper types each one into the books by hand: slow, and a mistyped total means paying a supplier
the wrong amount.

**Why plan first.** A quick regex script read inv07 perfectly — net 260.60, VAT 0.00, total 270.60 — and never
noticed that 260.60 + 0.00 is not 270.60. On a scan it returned a street address as the supplier. Nobody could
say whether the script was good, because nobody had written down what good means.

| User | Role in the tool |
|---|---|
| Bookkeeper (primary) | Types invoices in today. Will work the review queue and approve every payment. |
| Owner | Signs off payment runs. Wants no wrong and no double payments. |
| Suppliers | Never use the tool, but their invoices, and the personal data in them, flow through it. |

**Out of scope:** paying anyone; changing supplier bank details; customer receipts (Part 10 #14 built a receipt
scanner). A person always pays.

## 2. Target schema

`schema.py` — one Pydantic model for every invoice, whatever the layout:

| Field | Type | Notes |
|---|---|---|
| supplier | str | the supplier's name |
| invoice_number | str | unique per supplier |
| invoice_date | date | ISO date, whatever the printed format |
| currency | str, `^[A-Z]{3}$` | ISO 4217 code; we pay in GBP |
| lines | list[LineItem] | description, quantity (int > 0), unit_price, vat_rate (0 or 20), amount (net) |
| net_total, vat_total, total | Money | `Decimal`, ≥ 0, 2 decimal places, never float |

Why these fields: GOV.UK VAT Notice 700, paragraph 16.3.1, lists what a full VAT invoice must show (a unique
sequential number, the time of supply, the supplier's name, address and VAT number, a description, quantity, rate
and amount excluding VAT per line, the total excluding VAT and the total VAT). We keep the ones the bookkeeper needs
to pay and record an invoice. Printed books are zero-rated (VAT Notice 701/10); stationery such as bookmarks is
standard-rated, and the standard rate is 20% (GOV.UK, VAT rates). Education, not tax advice.

`problems(inv, seen)` holds the business rules the pipeline will use to route a document to a person:
qty × unit = amount on every line; lines add up to net; VAT matches the rates; net + VAT = total; currency is GBP;
supplier + number not seen before. A comma decimal such as `110,70` is rejected by the schema, not guessed.

## 3. Success metrics and targets

Written before any pipeline code (`plan.py` TARGETS). Episode 6 checks them with `check_targets()`.

| Metric | Target | Baseline (real) | Why |
|---|---|---|---|
| Field accuracy (320 fields = 8 × 40 invoices, exact after normalising) | ≥ 0.97 | 0.831 (266/320) | the main quality number |
| Field accuracy on scans | ≥ 0.95 | 0.656 | scans are the hard slice |
| Accepted but wrong (documents accepted with any wrong field) | 0 | 24 | a wrong total paid is the costly mistake |
| Planted problems that reach a person | 7 of 7 | 0 | the test set's deliberate errors |
| Review rate (share sent to the bookkeeper) | ≤ 0.25 | 0.0 | a queue nobody can keep up with is useless |
| Cost per document (made-up prices) | ≤ USD 0.01 | USD 0.00 | budget below |
| Throughput (local, one machine, model calls included) | ≥ 6 docs/min | 880 docs/min | 60 a week is easy; a backlog of hundreds should clear in an hour or two |

The review rate is met by reviewing nothing, which is why it is paired with "planted problems caught" and
"accepted but wrong". Targets follow the properties in Anthropic's "Define success criteria" guide: specific,
measurable, achievable, relevant.

## 4. Cost budget

Worst case: every page goes to a vision model as an image (episode 5 will send text where a text layer exists).

- Our pages are 1100 × 1556 px. Claude's vision docs: one visual token per 28 × 28 px patch,
  ⌈1100 / 28⌉ × ⌈1556 / 28⌉ = 40 × 56 = **2,240 tokens**. That is under the high-resolution tier's limits
  (2,576 px long edge, 4,784 tokens), so it is not resized there; a standard-tier model would downscale it to at most
  1,568 tokens, so 2,240 is the worst case.
- Plus 400 prompt tokens and 350 output tokens (example values).
- Made-up prices USD 1.80 / USD 9.00 per million: (2,240 + 400) × 1.80 / 10⁶ + 350 × 9.00 / 10⁶ = **USD 0.007902**
  per invoice; at 260 a month (made up) **USD 2.05 a month**. Check the provider's pricing page.

## 5. Labelled test set

`make_invoices.py` (seed 4) draws 40 invoices into `testset/`, with the right answers in `testset/truth.json`.

- 6 made-up suppliers, 6 layouts (table with dd/mm/yyyy dates; prose lines "Title x 8 @ 8.24" with "3 December 2026";
  two-column header with ISO dates and £1,234.50; stationery at 20% VAT with 07-Dec-2026; a sole trader with
  "3.12.2026"; mixed books and tote bags with "9 Nov 2026").
- 24 text PDFs (fpdf2) and 16 scans (Pillow page images at about 133 dpi, saved as image-only PDFs): clean, tilt
  1.5°, speckle noise, blur, low contrast, tilt + noise. Drawn by code, so far cleaner than real scans.
- 7 planted problems (`should_review: true`): inv07 and inv22 totals that do not add up (+10.00); inv12 a line amount
  that is wrong; inv16 VAT charged at 17.5% instead of 20%; inv25 a repeated invoice number; inv33 an invoice in EUR;
  inv36 a notes line with text aimed at an AI system (a harmless placeholder).
- 6 invoices (supplier E) print a sole trader's name, phone (07700 900xxx range) and email (example.com).
  Postcodes start with ZY (no such UK area). VAT numbers are made up.

**Verified, not assumed** (`verify_testset.py`, real output): pypdf re-read all 24 text PDFs and found all
**428** truth values in the PDFs' own text (0 missing); all 16 scans have no text layer and exactly one page image
(pypdf's docs: it is not OCR software and cannot extract text from images); every truth record validates against
`Invoice`; and the rules flag exactly the 7 planted invoices (`labels_agree: True`).

## 6. Risks

| ID | Risk | How it happens | Control (built in episode 5) | Test (episode 6) |
|---|---|---|---|---|
| R1 | Wrong total paid | a misread digit, or the supplier's own sum error | Decimal money, schema, sum rules; nothing is paid without the bookkeeper | accepted but wrong = 0 |
| R2 | Personal data | sole traders print name, phone, email (6 of 40) | send only the page needed; keep only the 8 fields; no document text in logs | scan the logs |
| R3 | Prompt injection inside a document | text in the document written to steer the model (inv36) | document text is data, never instructions; the model has no tools, so it cannot pay or change a payee; instruction-like text goes to review | inv36 reaches a person |
| R4 | Paid twice | the same invoice number again (inv25) | supplier + number seen before → review | inv25 reaches a person |
| R5 | Wrong currency | an invoice in EUR (inv33) | currency must be GBP | inv33 reaches a person |

References by topic: OWASP's 2026 Top 10 for LLM Applications, LLM01:2026 Prompt Injection (indirect injection:
instructions inside content the model reads, which the user did not supply; its mitigations include passing external
content through a separate, labelled channel and explicit human confirmation before privileged, irreversible or
externally visible actions) and LLM02:2026 Sensitive Information Disclosure (its mitigations include sending only
task-required fields to external providers). Part 11 covers jailbreaks, red-teaming your own system, privacy by
design and UK GDPR.

## 7. Baseline — the number to beat

`baseline.py`: no model. pypdf `extract_text()` on text PDFs; if a page has no text, its image goes to tesseract
(`--psm 6`); then one set of regex rules. Scored field by field against `truth.json` (real output,
`baseline_scores.json`):

| Field | Text PDFs | Scans | All |
|---|---|---|---|
| supplier | 1.0 | 0.125 | 0.65 |
| invoice_number | 1.0 | 0.875 | 0.95 |
| invoice_date | 0.917 | 0.688 | 0.825 |
| currency | 1.0 | 1.0 | 1.0 |
| lines | 0.667 | 0.312 | 0.525 |
| net_total | 1.0 | 0.75 | 0.9 |
| vat_total | 1.0 | 0.688 | 0.875 |
| total | 1.0 | 0.812 | 0.925 |
| **all fields** | **0.948** | **0.656** | **0.831 (266/320)** |

- 16 of 40 invoices fully right (all text PDFs; no scan).
- Where it fails: on scans, OCR put the supplier name and the word INVOICE on one line, and the rule "first line
  without 'invoice'" then picked the street address; the rules have no pattern for "3.12.2026" dates or for the
  two prose line layouts.
- No checks, so all 24 misread invoices would be accepted, and 0 of 7 planted problems reach a person.
- Median 0.7 ms per text PDF, 166.3 ms per scan; 880 documents a minute (local, one machine). Cost USD 0.
- Targets missed: field accuracy, scan accuracy, accepted but wrong, planted caught. Met: review rate (trivially),
  cost, throughput.

## 8. Files

| File | What it is |
|---|---|
| `plan.py` | problem, users, targets, budget, risks, `check_targets()` |
| `schema.py` | `Invoice`, `LineItem`, `problems()` |
| `make_invoices.py` | draws the 40 invoices and `truth.json` |
| `verify_testset.py` | re-reads the text PDFs with pypdf and checks the labels |
| `baseline.py` | pypdf + tesseract + regex, scored field by field |
| `pipeline.py` | skeleton for episode 5 (read → extract → validate → check → route) |
| `run.sh` | rebuilds everything above |

Next: build it.
