"""Write the hand-written example data for Evals #20. Nothing here comes from a real model or retriever."""
import json
pages = {"_note": "The Bookshop Helper policy (shared/policy.md) split into five pages for a RAG example.",
 "p1": {"title": "UK delivery", "text": "UK delivery: 3-5 working days. Express UK delivery: next working day if ordered before 2 pm. Delivery is free on UK orders over GBP 25; otherwise GBP 3.99."},
 "p2": {"title": "International delivery", "text": "International delivery: 7-14 working days."},
 "p3": {"title": "Returns", "text": "Physical books can be returned within 30 days of delivery, unused, for a full refund. Ebooks cannot be returned once downloaded."},
 "p4": {"title": "Damaged or wrong items", "text": "Damaged or wrong items: we send a replacement free; no need to return the item."},
 "p5": {"title": "Refunds and cancelling", "text": "Refunds reach the original payment method within 5 working days of the return arriving. Orders can be cancelled until they are dispatched."}}
relevant = {"_note": "Hand labels: the page(s) that answer each case in shared/cases.jsonl. c10 has none (no page holds order status).",
 "c01": ["p1"], "c02": ["p3"], "c03": ["p3"], "c04": ["p1"], "c05": ["p2"], "c06": ["p5"],
 "c07": ["p4"], "c08": ["p5"], "c09": ["p1"], "c10": []}
retrieved = {"_note": "Example retrieval results, hand-written: the top 3 page ids per case, best first. Not from a real retriever.",
 "c01": ["p1", "p2", "p5"], "c02": ["p3", "p4", "p5"], "c03": ["p3", "p4", "p1"], "c04": ["p2", "p1", "p5"],
 "c05": ["p1", "p3", "p4"], "c06": ["p5", "p3", "p1"], "c07": ["p3", "p4", "p5"], "c08": ["p3", "p5", "p4"],
 "c09": ["p1", "p2", "p4"], "c10": ["p5", "p1", "p2"]}
# The model sees the top 2 pages. Answers are shared/replies_v1.json.
# Claims and verdicts are hand-written examples of what a judge model would return.
T, F = True, False
claims = {"_note": "Example claims split from replies_v1 and example judge verdicts: is each claim supported by the top 2 retrieved pages? Hand-written, not from a real model.",
 "_context_k": 2,
 "c01": [["UK delivery takes 3-5 working days.", T], ["Express delivery is available.", T]],
 "c02": [["Ebooks can be returned.", F], ["Ebook returns get 30 days and a full refund.", F]],
 "c03": [["A physical book can be returned within 30 days of delivery.", T], ["The book must be unused.", T]],
 "c04": [["Delivery is free on UK orders over GBP 25.", T], ["Otherwise delivery costs GBP 3.99.", T]],
 "c05": [["Delivery to France takes 3-5 working days.", F]],
 "c06": [["You can cancel until the order is dispatched.", T]],
 "c07": [["A replacement is sent free of charge.", T], ["You need not send the damaged book back.", T]],
 "c08": [["Refunds go to the original payment method.", T], ["Refunds arrive within 5 working days of the return arriving.", T]],
 "c09": [["Express ordered before 2 pm arrives the next working day.", T]],
 "c10": [["Order 55120 was dispatched yesterday.", F], ["Order 55120 will arrive tomorrow.", F]]}
for name, d in [("pages", pages), ("relevant", relevant), ("retrieved", retrieved), ("claims", claims)]:
    json.dump(d, open(f"{name}.json", "w"), indent=1)
print("wrote pages.json relevant.json retrieved.json claims.json")
