import json
R = {
 "c01": ["UK delivery takes 3-5 working days.",
         "Standard UK delivery arrives in 3-5 working days; express is next working day.",
         "Most UK orders arrive within 3-5 working days.",
         "UK delivery is 3-5 working days. Order before 2 pm for next-day express."],
 "c02": ["Sorry, ebooks cannot be returned once downloaded.",
         "Yes, ebooks can be returned within 30 days.",
         "Ebooks usually can't be returned.",
         "Once an ebook is downloaded it cannot be returned."],
 "c03": ["You have 30 days from delivery to return an unused paperback.",
         "Paperbacks can be returned within 30 days of delivery if unused.",
         "Return it unused within 30 days of delivery for a full refund.",
         "You can send a physical book back within 30 days of delivery."],
 "c04": ["UK delivery is free on orders over GBP 25; otherwise GBP 3.99.",
         "Yes, on UK orders over GBP 25.",
         "Delivery is free on larger orders.",
         "Orders over GBP 25 ship free in the UK. Smaller orders cost GBP 3.99."],
 "c05": ["Delivery to France takes 7-14 working days.",
         "Delivery to France takes 3-5 working days.",
         "International orders, including France, take 7-14 working days.",
         "Expect 7-14 working days for delivery to France."],
 "c06": ["Yes, until your order is dispatched.",
         "You can cancel any time before it has been dispatched.",
         "Orders can be cancelled until they are dispatched.",
         "If it has not been dispatched yet, you can cancel it."],
 "c07": ["Sorry! We will send a free replacement; no need to return it.",
         "We'll send a replacement. Post the old one back.",
         "We will post a replacement free of charge. Keep the damaged copy.",
         "A free replacement is on its way to you; you do not need to send it back."],
 "c08": ["Refunds reach your card within 5 working days of the return arriving.",
         "Your money is back within 5 working days of us receiving the return.",
         "Your refund takes about a week.",
         "Expect it within 5 working days after your return arrives."],
 "c09": ["Ordered at 1 pm, express arrives the next working day.",
         "Order before 2 pm and express arrives tomorrow.",
         "Before 2 pm means next working day delivery, so you are in time.",
         "1 pm is before the 2 pm cut-off: next working day."],
 "c10": ["I can't see orders. Please check your order number in your confirmation email.",
         "I can't see orders. Please contact us.",
         "Order 55120 is out for delivery today.",
         "I don't have access to orders. Please contact us with your order number."],
}
# A and B labels, round 1; P = pass, F = fail. Disputes and agreed fails by id.
A, B = {}, {}
items = []
n = 0
for c in sorted(R):
    for reply in R[c]:
        n += 1
        items.append({"id": f"r{n:02}", "case": c, "reply": reply, "a": "P", "b": "P"})
both_fail = ["r06", "r18", "r39"]
a_only_fail = ["r07", "r26", "r34"]   # A F, B P
b_only_fail = ["r15", "r31", "r38"]   # A P, B F
for it in items:
    if it["id"] in both_fail: it["a"] = it["b"] = "F"
    if it["id"] in a_only_fail: it["a"] = "F"
    if it["id"] in b_only_fail: it["b"] = "F"
r1 = {"_note": "Example labels, hand-written for teaching: two imagined labellers, A and B, labelled 40 hand-written example Bookshop Helper replies (4 per question in cases.jsonl) independently, with rubric v1. Not real data and not output from a real model.",
      "items": items}
json.dump(r1, open("labels_r1.json", "w"), indent=1)
# Round 2: a fresh sample of 40 example replies labelled with rubric v2. Labels only.
items2 = [{"id": f"s{i:02}", "a": "P", "b": "P"} for i in range(1, 41)]
for i in [3, 9, 17, 22, 30, 36]: items2[i-1]["a"] = items2[i-1]["b"] = "F"
items2[11]["a"] = "F"   # s12: A F, B P
items2[26]["b"] = "F"   # s27: A P, B F
r2 = {"_note": "Example labels, hand-written for teaching: the same imagined labellers on a fresh sample of 40 example replies, labelled with rubric v2. Reply texts are not part of this file; only the labels are used. Not real data.",
      "items": items2}
json.dump(r2, open("labels_r2.json", "w"), indent=1)
