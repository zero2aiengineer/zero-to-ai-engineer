"""Structured logs for the extractor (Capstone #6): JSON lines, one event per document and one per batch.

Part 8 #4 (logging safely): logs are an allow-list. Only the keys in ALLOWED are ever written; document text,
fields and model replies never are. Every string also passes through redact() as a second net.
"""
import json, logging, re
from datetime import datetime, timezone

PHONE = re.compile(r"(?<!\d)(?:\+44\s?|0)\d{2,4}\s?\d{3,4}\s?\d{3,4}(?!\d)")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
ALLOWED = ("file", "kind", "route", "decision", "reasons", "retries", "retry_codes", "ms", "input_tokens",
           "output_tokens", "usd", "rules", "documents", "accepted", "reviewed", "wall_s", "usd_total")


def redact(text):
    """Phone numbers and emails are never fields we extract: mask them before text leaves the machine or
    reaches a log. A second net, not the main control (OWASP LLM02:2026: classifiers, not regex alone)."""
    return EMAIL.sub("[EMAIL]", PHONE.sub("[PHONE]", text))


def scrub(v):
    if isinstance(v, str):
        return redact(v)
    if isinstance(v, list):
        return [scrub(x) for x in v]
    if isinstance(v, dict):
        return {k: scrub(x) for k, x in v.items()}
    return v


class JsonLines(logging.Formatter):
    def format(self, rec):
        out = {"ts": datetime.fromtimestamp(rec.created, timezone.utc).isoformat(timespec="milliseconds"),
               "level": rec.levelname, "event": rec.getMessage()}
        out.update({k: scrub(v) for k, v in getattr(rec, "fields", {}).items() if k in ALLOWED})
        return json.dumps(out, default=str)


def get_logger(path):
    log = logging.getLogger("invoices")
    log.setLevel(logging.INFO)
    log.handlers.clear()
    h = logging.FileHandler(path, mode="w")
    h.setFormatter(JsonLines())
    log.addHandler(h)
    return log


def log_batch(log, results, wall, rules):
    for r in results:
        u = r.get("usage") or {}
        log.info("document", extra={"fields": dict(r, input_tokens=u.get("input_tokens", 0),
                                                   output_tokens=u.get("output_tokens", 0), ms=r["ms"]["total"])})
    log.info("batch", extra={"fields": dict(documents=len(results), rules=rules, wall_s=round(wall, 2),
                                            accepted=sum(r["decision"] == "accept" for r in results),
                                            reviewed=sum(r["decision"] == "review" for r in results),
                                            usd_total=round(sum(r["usd"] for r in results), 6))})
