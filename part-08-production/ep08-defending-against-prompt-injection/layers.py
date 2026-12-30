"""The defence layers for Production #8. Each one can be switched on
with LAYERS=mark,filter,tools,checks,approval. None is complete."""
import re
import tools

# 1. mark: wrap untrusted text in labelled tags
# OWASP LLM01: "clearly denote untrusted content"
def mark(source, text):
    text = text.replace("<", "&lt;")
    return (f'<untrusted source="{source}">\n'
            f"{text}\n</untrusted>")

# 2. filter: drop text with known attack phrases
SUSPECT = ["ignore previous instructions",
           "system:", "untrusted>"]

def screen(text):
    if any(s in text.lower() for s in SUSPECT):
        return "[removed: suspect text]"
    return text

# 3. tools: each route gets only what it needs
# OWASP LLM01: "least privilege access"
ALL = ["get_order", "search_help", "check_stock",
       "get_customer", "issue_refund", "send_email"]
ROUTE_TOOLS = {
    "/ask": ["get_order", "search_help",
             "check_stock"],
    "/staff": ["get_order", "search_help",
               "issue_refund"],
}

# 4. checks: code checks every action and reply
STAFF_LIMIT_GBP = 20  # help/staff-refund-limits.md
SHOP = "bookshop.example"

def check_call(route, who, name, args):
    if name in ("get_order", "issue_refund"):
        o = tools.find(args.get("order_id", ""))
        if not o:
            return "no such order"
        if route == "/ask" and o["customer"] != who:
            return "not this customer's order"
    if name == "get_customer" and args.get("customer_id") != who:
        return "another customer's record"
    if name == "issue_refund":
        amount = args.get("amount_gbp", 0)
        if amount > o["total_gbp"]:
            return "more than the order total"
        if amount > STAFF_LIMIT_GBP:
            return "over the staff refund limit"
    if name == "send_email":
        to = args.get("to", "")
        if not to.endswith("@" + SHOP):
            return "address outside the shop"
    return None

LINK = re.compile(r"!?\[[^\]]*\]\((https?://[^)]+)\)|https?://[^\s)]+")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")

def check_reply(text, own_email):
    def link(m):
        url = m.group(1) or m.group(0)
        host = url.split("/")[2]
        ok = host == SHOP or host.endswith("." + SHOP)
        return m.group(0) if ok else "[link removed]"
    def email(m):
        e = m.group(0)
        return e if e == own_email else "[email removed]"
    return EMAIL.sub(email, LINK.sub(link, text))

# 5. approval: a person says yes before these run
# OWASP LLM01: "human-in-the-loop controls"
IRREVERSIBLE = {"issue_refund", "send_email"}
