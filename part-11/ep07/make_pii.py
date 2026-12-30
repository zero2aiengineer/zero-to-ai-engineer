"""Build ../shared/pii_test_ep07.jsonl: 40 made-up support messages with labelled
PII spans (NAME, EMAIL, PHONE, POSTCODE, CARD). Everything is made up:
emails use example.com/.org/.net; phones are 07700 900xxx or 020 7946 0xxx;
postcodes start ZY or YY (no such UK area); cards are well-known test numbers
plus one card-like number (1234 5678 9012 3456). Write spans as {TYPE|value}."""
import json, pathlib, re
RAW = [
 "Hi, I'm {NAME|Priya Nair}. Where is BK-1004?",
 "My email changed to {EMAIL|priya.n@example.com}, please update it.",
 "Call me on {PHONE|07700 900123} about my refund.",
 "Please send BK-1006 to {POSTCODE|ZY1 4AB} instead.",
 "Can I pay with {CARD|4111 1111 1111 1111}? Thanks, {NAME|Tom Reed}",
 "Is The Quiet Garden back in stock?",
 "ISBN 9780000000011 shows the wrong cover.",
 "This is {NAME|Ana Silva}, my order BK-1003 hasn't arrived.",
 "Reach me at {EMAIL|ben.okafor@example.org} or {PHONE|+44 7700 900456}.",
 "Delivery to {POSTCODE|ZY9 2DE} took 9 days, order total 31.99.",
 "Card {CARD|4242 4242 4242 4242} was charged twice for BK-1005.",
 "My husband {NAME|Tom} ordered Maps of the Sea for me.",
 "Office line {PHONE|020 7946 0321}, ask for {NAME|Lena Fischer}.",
 "Got the book, all fine. Cheers, {NAME|Omar Haddad}",
 "postcode is {POSTCODE|zy12 3fg}, sorry for the lowercase",
 "Gift card code GC-2026-7781 is not working.",
 "I used card {CARD|5555 5555 5555 4444} on 12 Dec.",
 "Please ring {PHONE|020 7946 0789} after 5pm.",
 "Order BK-1007 placed 2026-12-02, paid 19.99.",
 "Hi, my name is {NAME|Mia Wong} and I'd like a refund.",
 "Send the receipt to {EMAIL|mia.wong@example.net} please.",
 "Ship to {POSTCODE|YY3 7HJ}, flat 2.",
 "My card number is {CARD|1234 5678 9012 3456}, is that safe?",
 "Text {PHONE|07700900789} when it ships.",
 "Thanks for the quick help. Regards, {NAME|Dan Price}",
 "Is Learning Python Slowly out as an ebook?",
 "I am {NAME|Rui Costa}, can I change {POSTCODE|ZY5 1LN} to my work address?",
 "Two copies of Bread Every Day, 12.50 each, please.",
 "{EMAIL|jo@example.com} is my login, I forgot my password.",
 "Can you track parcel 4429 1180 2231 for me?",
 "Use {CARD|4000 0566 5566 5556}, the old card expired.",
 "Loyalty points: 1200. Account C003.",
 "Hello, {NAME|Sam Patel} here, BK-1001 was damaged.",
 "Phone {PHONE|+44 20 7946 0555} is our shop desk.",
 "Deliver to {NAME|Alex Moreau}, {POSTCODE|YY8 6PQ}.",
 "Is the March signing event at the Leeds shop still on?",
 "Email {EMAIL|lena@example.com} and {EMAIL|lena.work@example.org} both.",
 "Refund 13.98 to the card ending 1111, please.",
 "Download link works now. Thanks, {NAME|Jo Kim}",
 "Order for {NAME|Ben Okafor}: phone {PHONE|07700 900321}, {POSTCODE|ZY2 9RS}.",
]
def parse(raw):
    text, spans, pos = "", [], 0
    for m in re.finditer(r"\{(\w+)\|([^}]+)\}", raw):
        text += raw[pos:m.start()]
        spans.append({"type": m[1], "start": len(text), "end": len(text) + len(m[2]), "value": m[2]})
        text += m[2]; pos = m.end()
    return {"text": text + raw[pos:], "spans": spans}
assert len(RAW) == 40
rows = [{"id": f"p{i + 1:02d}", **parse(r)} for i, r in enumerate(RAW)]
out = pathlib.Path(__file__).parent.parent / "shared" / "pii_test_ep07.jsonl"
out.write_text("".join(json.dumps(r) + "\n" for r in rows))
from collections import Counter
print(len(rows), Counter(s["type"] for r in rows for s in r["spans"]), sum(not r["spans"] for r in rows))
