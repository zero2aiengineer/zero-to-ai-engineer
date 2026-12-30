"""Write replies_ep12.json: the stub's hand-written "example replies" (See and Hear #12).

No model wrote these. For most receipts the reply copies the answer key
(merchant as printed, so capitals follow the receipt). On 8 harder receipts
we plant a realistic, labelled mistake so the scoring and checks have
something to find. Each planted mistake is listed in "planted".
"""
import copy, json

truth = json.load(open("truth.json"))
replies, planted = {}, {}
for i, (name, t) in enumerate(truth.items()):
    r = {k: copy.deepcopy(t[k]) for k in ("merchant", "date", "order_id", "items", "postage_gbp", "total_gbp")}
    if i % 2:
        r["merchant"] = r["merchant"].upper()            # copied as printed
    replies[name] = r


def plant(name, why, change):
    change(replies[name])
    planted[name] = why


plant("r18.png", "total 60.96 read as 60.36", lambda r: r.update(total_gbp=60.36))
plant("r21.png", "total 42.48 read as 42.18", lambda r: r.update(total_gbp=42.18))
plant("r22.png", "05/11/2026 read month-first", lambda r: r.update(date="2026-05-11"))
plant("r24.png", "order BK-1117 read as BK-1177", lambda r: r.update(order_id="BK-1177"))
plant("r26.png", "Night Trains read as Night Trams", lambda r: r["items"][0].update(title="Night Trams"))
plant("r27.png", "line 14.99 read as 4.99", lambda r: r["items"][0].update(line_gbp=4.99))
plant("r29.png", "year 2026 read as 2028", lambda r: r.update(date="2028-10-10"))
plant("r30.jpg", "York read as Cork", lambda r: r.update(merchant="MADE-UP BOOKS, CORK"))
json.dump({"label": "example replies, hand-written; no model wrote these",
           "planted": planted, "replies": replies}, open("replies_ep12.json", "w"), indent=1)
print(len(replies), "replies,", len(planted), "with planted mistakes")
