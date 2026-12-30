"""The plan as data: users, targets, budget and risks. PLAN.md explains each one in prose.

Everything here is made up for a made-up UK bookshop. Shop amounts are GBP.
Prices for the cost maths are MADE UP (not any provider's price): check the provider's pricing page.
"""
import math

PROBLEM = ("About 60 supplier invoices a week arrive as PDFs (made-up figure): some with a text layer, "
           "some scanned. The bookkeeper types each one into the books by hand.")
USERS = {
    "bookkeeper": "types invoices in today; will check the review queue and approve payments",
    "owner": "signs off payment runs; wants no wrong or double payments",
    "suppliers": "never use the tool, but their invoices (and personal data) flow through it",
}
OUT_OF_SCOPE = ["paying anyone", "changing supplier bank details", "customer receipts (Part 10 #14)"]

# Targets for episode 6. "base" is filled from baseline_scores.json by check_targets().
TARGETS = {
    "field_accuracy":     (">=", 0.97),   # share of the 320 fields exactly right (8 fields x 40 docs)
    "scan_accuracy":      (">=", 0.95),   # the same, scans only
    "accepted_but_wrong": ("<=", 0),      # documents accepted with any wrong field
    "planted_caught":     (">=", 7),      # of the 7 planted problems, how many reach a person
    "review_rate":        ("<=", 0.25),   # share of documents sent to the bookkeeper
    "usd_per_doc":        ("<=", 0.01),   # API cost per document, made-up prices
    "docs_per_minute":    (">=", 6),      # local, one machine, model calls included
}

# Budget: worst case, every page goes to a vision model as an image.
PRICE_IN, PRICE_OUT = 1.80, 9.00        # MADE-UP USD per million tokens
PROMPT_TOKENS, OUTPUT_TOKENS = 400, 350  # example values: instructions + schema in, one invoice's JSON out
PAGE_PX = (1100, 1556)                   # our scans: A4 at about 133 dpi
INVOICES_PER_MONTH = 260                 # made up: about 60 a week


def image_tokens(w, h):
    """Claude vision docs: one visual token per 28 x 28 px patch (checked 2026-12-26).
    1100 x 1556 is under the high-resolution tier's limits, so it is not resized there."""
    return math.ceil(w / 28) * math.ceil(h / 28)


def usd_per_doc(pages=1):
    tin = image_tokens(*PAGE_PX) * pages + PROMPT_TOKENS
    return round(tin * PRICE_IN / 1e6 + OUTPUT_TOKENS * PRICE_OUT / 1e6, 6)


RISKS = [
    dict(id="R1", risk="wrong total paid", how="a misread digit, or a supplier's own sum error",
         control="Decimal money, schema, sum rules, nothing paid without the bookkeeper", test="accepted_but_wrong = 0"),
    dict(id="R2", risk="personal data", how="sole traders print name, phone, email (6 of 40 test invoices)",
         control="send only the page needed, keep only the 8 fields, no document text in logs", test="log scan in episode 6"),
    dict(id="R3", risk="prompt injection", how="text inside a document written to steer the model (inv36)",
         control="document text is data, the model has no tools, instruction-like text goes to review", test="inv36 reaches a person"),
    dict(id="R4", risk="paid twice", how="the same invoice number sent again (inv25)",
         control="rule: supplier + number seen before -> review", test="inv25 reaches a person"),
    dict(id="R5", risk="wrong currency", how="an invoice in EUR (inv33)",
         control="rule: currency must be GBP", test="inv33 reaches a person"),
]


def check_targets(scores):
    """Compare a scores dict (as baseline.py writes it) with TARGETS. Returns {name: (value, target, met)}."""
    scores = dict(scores, field_accuracy=scores["field_accuracy"]["all"], scan_accuracy=scores["field_accuracy"]["scan"])
    out = {}
    for k, (op, goal) in TARGETS.items():
        v = scores[k]
        out[k] = (v, f"{op} {goal}", v >= goal if op == ">=" else v <= goal)
    return out
