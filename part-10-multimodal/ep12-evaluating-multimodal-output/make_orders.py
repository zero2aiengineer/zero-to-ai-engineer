"""Make orders_ep12.json (argv: shared orders.json, output path): the 7 shared orders unchanged plus 23 new made-up ones (See and Hear #12).

Each receipt in the test set belongs to one order, so the "order id exists" check
has a real order list to look in. All data is made up; prices are GBP (a UK shop).
"""
import json, random, sys
from datetime import date, timedelta

BOOKS = [("The Quiet Garden", 9.99), ("Maps of the Sea", 22.0), ("Bread Every Day", 12.5),
         ("Small Engines", 8.99), ("Night Trains", 10.99), ("Atlas of Rain", 18.0),
         ("The Long Tide", 19.99), ("Python for Gardeners", 14.99)]
POST = {"uk_standard": 3.99, "international": 9.99, "collect": 0.0}

shared = json.load(open(sys.argv[1]))
r = random.Random(12)
new = []
for k in range(23):
    n = r.choice([1, 1, 2, 2, 3])
    items = [{"title": t, "qty": r.choice([1, 1, 1, 2]), "price_gbp": p}
             for t, p in r.sample(BOOKS, n)]
    ship = r.choice(list(POST))
    total = round(sum(i["qty"] * i["price_gbp"] for i in items) + POST[ship], 2)
    placed = date(2026, 10, 1) + timedelta(days=r.randrange(0, 84))   # up to 2026-12-23
    new.append({"id": f"BK-{1101 + k}", "customer": f"C{r.randrange(1, 9):03d}", "items": items,
                "total_gbp": total, "status": "delivered", "placed": placed.isoformat(),
                "delivered": None, "shipping": ship})
json.dump(shared + new, open(sys.argv[2], "w"), indent=1)
print(len(shared + new), "orders;", new[0]["id"], "...", new[-1]["id"])
