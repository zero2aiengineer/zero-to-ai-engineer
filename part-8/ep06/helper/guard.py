"""Guardrails: plain checks in code before and after the model call."""
import html, json, pathlib, re
from urllib.parse import urlparse
from pydantic import BaseModel, Field, ValidationError

SHARED = pathlib.Path(__file__).resolve().parents[2] / "shared"
ORDERS = {o["id"]: o["customer"]
          for o in json.loads((SHARED / "orders.json").read_text())}
EMAILS = {c["email"]: c["id"]
          for c in json.loads((SHARED / "customers.json").read_text())}

# ---------- input gate: runs before the model ----------
class Ask(BaseModel):
    message: str = Field(min_length=1,
                         max_length=500)

PII = [(r"[\w.+-]+@[\w-]+\.[\w.]+", "[email]"),
       (r"\b(?:\d[ -]?){13,16}\b", "[card]"),
       (r"\b0\d{4} ?\d{6}\b", "[phone]")]

def redact(text):
    for pattern, label in PII:
        text = re.sub(pattern, label, text)
    return text

DENY = r"poem|homework|essay|recipe|bitcoin"
ALLOW = (r"order|deliver|return|refund|book"
         r"|stock|gift card|account|password"
         r"|loyalty|discount|cancel|damaged"
         r"|BK-\d{4}")

def check_input(text):
    """Return None if the message may go on, else a reason."""
    if re.search(DENY, text, re.I):
        return "off_topic"
    if not re.search(ALLOW, text, re.I):
        return "not_shop_topic"
    return None

# ---------- output gate: runs after the model ----------
class Reply(BaseModel):
    answer: str = Field(max_length=600)
    sources: list[str]

OUR_HOST = "help.bookshop.example"
PROMISE = r"guarantee|promise|no questions asked"

def check_output(raw, customer):
    """Return (Reply, None) if the reply may be shown, else (None, reason)."""
    try:
        reply = Reply.model_validate_json(raw)
    except ValidationError:
        return None, "schema"
    a = reply.answer
    if re.search(PROMISE, a, re.I):
        return None, "promise"
    if any(int(d) > 30 for d in re.findall(r"(\d+) days", a)):
        return None, "promise"
    for oid in re.findall(r"BK-\d{4}", a):
        if ORDERS.get(oid) != customer:
            return None, "other_customer"
    for email in re.findall(r"[\w.+-]+@[\w-]+\.[\w.]+", a):
        if EMAILS.get(email, customer) != customer:
            return None, "other_customer"
    for url in re.findall(r"https?://\S+", a):
        if urlparse(url).hostname != OUR_HOST:
            return None, "link"
    return reply, None

def render(answer):
    """Escape before the reply goes into our HTML page."""
    return ('<p class="bot">'
            + html.escape(answer) + "</p>")

FALLBACK = ("Sorry, I can't help with that here. Our support team "
            "answers chat 8 am to 8 pm, Mon to Sat (UK time).")
