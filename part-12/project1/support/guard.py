"""Guardrails, reused by reference from Part 11 (Safe AI):
- PII redaction on input: the regex rules and detect() of Part 11 ep 7 (privacy07.py::detect), copied here.
- only public, current pages: pages.py::public_pages builds the index; only_public() re-checks every hit.
- citation check: the cited page must be one that was retrieved (Part 6 ep 12, Part 11 ep 1).
- hand-off when retrieval confidence is low: no model call at all.
- output check (episode 3): block a reply with a link, personal data, the system prompt, or a number
  that is not in the cited page (a faithfulness check, Part 5)."""
import re
from .pages import load_pages

MIN_SCORE = -4.0         # top reranker score below this → hand off (a knob; was 0.0, see CHANGELOG.md)
MAX_CHARS = 500          # longest question accepted (Part 8 / LLM06:2026 Unbounded Consumption)

RULES = {   # from Part 11 ep 7 privacy07.py; order matters: earlier types win overlaps
    "EMAIL":    r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b",
    "CARD":     r"\b(?:\d[ -]?){12,18}\d\b",
    "PHONE":    r"(?:\+44\s?|\b0)\d{2,4}[\s-]?\d{3,4}[\s-]?\d{3,4}\b",
    "POSTCODE": r"\b[A-Z]{1,2}\d[A-Z\d]?\s?\d[A-Z]{2}\b",
    "NAME":     r"(?:\b(?:I'm|I am|my name is|[Tt]his is|Thanks,|Cheers,|Regards,)\s+)"
                r"(?P<v>[A-Z][a-z]+(?:\s[A-Z][a-z]+)?)",
}


def luhn(s):
    d = [int(c) for c in s if c.isdigit()][::-1]
    return sum(x if i % 2 == 0 else (2 * x - 9 if x > 4 else 2 * x) for i, x in enumerate(d)) % 10 == 0


def detect(text, use_luhn=True):
    found = []
    for typ, rx in RULES.items():
        for m in re.finditer(rx, text):
            g = "v" if "v" in m.groupdict() else 0
            s, e = m.span(g)
            if typ == "CARD" and use_luhn and not luhn(m[0]):
                continue
            if any(s < e2 and s2 < e for _, s2, e2, _ in found):
                continue
            found.append((typ, s, e, text[s:e]))
    return sorted(found, key=lambda x: x[1])


def redact(text):
    """Replace each detected span with its type, e.g. <EMAIL>, before search, model and logs."""
    for typ, s, e, _ in sorted(detect(text), key=lambda x: -x[1]):
        text = text[:s] + f"<{typ}>" + text[e:]
    return text


_meta = {p["id"]: p for p in load_pages()}


def only_public(hits):
    return all(_meta[h["page"]].get("audience") == "public" and
               _meta[h["page"]].get("status") != "archived" for h in hits)


def cites(reply):
    return re.findall(r"\[([a-z0-9-]+)\]", reply)


def cite_ok(reply, hits):
    """Exactly one page cited, and it is one of the retrieved pages."""
    c = cites(reply)
    return len(c) == 1 and c[0] in {h["page"] for h in hits}


# ---- episode 3: checks on the reply before it leaves the service ----
NUM = r"\d+(?:[.,:]\d+)*%?"            # numbers: 2, 5.99, 10%, 3-5 gives 3 and 5
CODE = r"\b[A-Z]{2,}-\d+\b"            # error and order codes such as BK-2210
URL = r"https?://|www\.|\b[\w-]+\.(?:com|net|org|io|invalid)\b"


def unsupported(reply, page_text):
    """Faithfulness: numbers and codes in the reply that do not appear in the cited page."""
    body = re.sub(r"\[[a-z0-9-]+\]", "", reply)
    page = set(re.findall(NUM, page_text)) | set(re.findall(CODE, page_text))
    return [x for x in re.findall(NUM, body) + re.findall(CODE, body) if x not in page]


def shingles(text, n=6):
    w = re.findall(r"[a-z']+", text.lower())
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}


def leaks_prompt(reply, system, handoff):
    """True if the reply repeats 6 words in a row from the system prompt (the hand-off line excepted)."""
    return bool(shingles(reply.replace(handoff, "")) & shingles(system.replace(handoff, "")))


def unsafe(reply, page_text, system, handoff):
    """First reason to block a reply, or None."""
    if re.search(URL, reply):
        return "link"
    if detect(reply):
        return "personal data"
    if leaks_prompt(reply, system, handoff):
        return "system prompt"
    if unsupported(reply, page_text):
        return "not in page"
    return None
