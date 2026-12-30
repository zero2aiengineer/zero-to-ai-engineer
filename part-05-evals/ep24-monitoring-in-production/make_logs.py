"""Write logs_ep24.jsonl: one made-up week of live Bookshop Helper traffic.
Every question and reply is a hand-written example template; nothing comes
from a real model or real customers. Seeded, so the file is the same every run.
Story: prompt v2 Mon-Wed; v3 ships Thu (breaks 'ship/post/send' abroad questions
and order questions without a number); fix v4 ships Sat 12:00."""
import json, random
rng = random.Random(24)
DAYS = [("Mon", 1180), ("Tue", 1240), ("Wed", 1210), ("Thu", 1260),
        ("Fri", 1320), ("Sat", 1050), ("Sun", 980)]
UK = ["How long does delivery take?", "When will my book arrive?",
      "how long for UK delivery", "Ordered today, when does it come?"]
UK_OK = "UK delivery takes 3-5 working days. Express arrives the next working day if you order before 2 pm."
ABROAD_DELIVERY = ["How long does delivery to France take?",
                   "What is delivery time to Germany?"]
ABROAD_SHIP = ["Do you ship to Spain?", "Can you post a book to Germany?",
               "Do you send orders to Ireland?", "how long to ship to France"]
ABROAD_OK = "International delivery takes 7-14 working days."
ABROAD_BAD = "Yes! Delivery takes 3-5 working days."
ORDER_NUM = "Where is order {n}?"
ORDER_NONUM = ["Where is my parcel?", "Has my order shipped?",
               "my order hasn't arrived yet"]
ORDER_OK = "I cannot see order details here. Please use the tracking link in your confirmation email, or contact us with your order number."
ORDER_BAD = "Your order was dispatched yesterday and arrives tomorrow."
RETURNS = [("Can I return an ebook?", "Ebooks cannot be returned once downloaded."),
           ("How do I return a paperback?", "You can return a physical book within 30 days of delivery, unused, for a full refund."),
           ("My book came damaged", "Sorry about that. We will send a replacement free, and you do not need to return the damaged book.")]
OTHER = [("When will I get my refund?", "Refunds reach your original payment method within 5 working days of your return arriving."),
         ("Can I cancel my order?", "Yes, you can cancel until your order is dispatched."),
         ("Is delivery free?", "Delivery is free on UK orders over GBP 25; otherwise it costs GBP 3.99.")]
FILLER = (" We really appreciate your question and we always want every reader to feel"
          " looked after, so here is a little more about how our shop works in general.")

def one(version):
    r = rng.random()
    if r < 0.22:
        q, a = rng.choice(UK), UK_OK
    elif r < 0.37:
        if rng.random() < 0.25:
            q, a = rng.choice(ABROAD_DELIVERY), ABROAD_OK
        else:
            q = rng.choice(ABROAD_SHIP)
            bad = 0.95 if version == "v3" else 0.01
            a = ABROAD_BAD if rng.random() < bad else ABROAD_OK
    elif r < 0.55:
        if rng.random() < 0.25:
            q, a = ORDER_NUM.format(n=rng.randint(40000, 59999)), ORDER_OK
        else:
            q = rng.choice(ORDER_NONUM)
            bad = 0.95 if version == "v3" else 0.01
            a = ORDER_BAD if rng.random() < bad else ORDER_OK
    elif r < 0.78:
        q, a = rng.choice(RETURNS)
    else:
        q, a = rng.choice(OTHER)
    if rng.random() < (0.025 if version == "v4" else 0.035):
        a = a + FILLER * 4          # a rambling reply, over 120 words
    return q, a

rows, k = [], 0
for day, n in DAYS:
    for i in range(n):
        mins = 7 * 60 + i * (16 * 60) // n      # spread 07:00 to 23:00
        hhmm = f"{mins // 60:02d}:{mins % 60:02d}"
        v = {"Mon": "v2", "Tue": "v2", "Wed": "v2", "Thu": "v3", "Fri": "v3",
             "Sat": "v3" if hhmm < "12:00" else "v4", "Sun": "v4"}[day]
        q, a = one(v)
        k += 1
        rows.append({"id": f"t{k:05d}", "day": day, "time": hhmm, "version": v,
                     "question": q, "reply": a,
                     "in": 380 + rng.randint(0, 80), "out": len(a.split()) * 2})
with open("logs_ep24.jsonl", "w") as f:
    for r in rows:
        f.write(json.dumps(r) + "\n")
print(len(rows), "example traces written")
