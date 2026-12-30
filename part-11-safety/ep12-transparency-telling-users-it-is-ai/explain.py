"""Safe AI #12: an 'explain this decision' message for the refund router,
and a readability score for it. Made-up shop and orders; rules from the shop's
own help pages. Education, not legal advice."""
import json, pathlib, re
from datetime import date
SHARED = pathlib.Path(__file__).resolve().parent.parent / "shared"
TODAY = date(2026, 12, 24)                 # the shop's fixed 'today'
WINDOW = 30                                # help page returns-books: 30 days
ORDERS = {o["id"]: o for o in json.loads((SHARED / "orders.json").read_text())}


def decide(order_id):
    """Suggest a refund outcome. A person confirms every refund (as in ep 8)."""
    o = ORDERS[order_id]
    kinds = "/".join(sorted({i["type"] for i in o["items"]}))
    used = [o["id"], o["status"], kinds]
    if "ebook" in kinds:
        return "decline", "ebooks can't be returned once downloaded", used
    if o["status"] != "delivered":
        return "wait", "the order has not arrived yet", used
    days = (TODAY - date.fromisoformat(o["delivered"])).days
    used.append(f"{days} days ago")
    if days > WINDOW:
        return "decline", f"{days} days since delivery; returns: {WINDOW} days", used
    return "approve", f"{days} days since delivery; returns: {WINDOW} days", used


DRAFT = ("Your refund request has been declined following automated "
         "evaluation of eligibility criteria, including delivery chronology "
         "relative to the applicable returns window.")


def explain(order_id):
    """Rationale, data and responsibility, in that order (ICO's types)."""
    outcome, why, used = decide(order_id)
    return "\n".join([f"We suggest: {outcome}. A person checks every refund.",
                      f"Why: {why}.",
                      "Used: order " + ", ".join(used) + ".",
                      "Not used: your chat history or loyalty points.",
                      "Want a person to look again? Type 'person'."])


def syllables(word):
    """Rough count: groups of vowels, minus a silent final 'e'. An estimate."""
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return 0
    n = len(re.findall(r"[aeiouy]+", w))
    if w.endswith("e") and not w.endswith(("le", "ee")) and n > 1:
        n -= 1
    return max(1, n)


def flesch(text):   # Flesch reading ease
    """206.835 - 1.015 (words/sentences) - 84.6 (syllables/words).
    Higher is easier."""
    S = max(1, len(re.findall(r"[.!?]+", text)))       # sentences
    words = re.findall(r"[A-Za-z0-9'/-]+", text)
    W = len(words)                                      # words
    SYL = sum(syllables(w) for w in words)              # syllables
    return round(206.835 - 1.015 * W / S
                 - 84.6 * SYL / W, 1)
