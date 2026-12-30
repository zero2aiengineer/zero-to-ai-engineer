"""Writes real.jsonl, hard.jsonl and synthetic.jsonl for Evals #8.
real.jsonl: the 20 log messages picked by random.Random(8).sample, each with a must_include phrase a person wrote from policy.md.
hard.jsonl and synthetic.jsonl: hand-written. Everything here is made up for teaching; no real customer data."""
import json, random

log = [json.loads(l) for l in open("logs.jsonl")]
picked = random.Random(8).sample(log, 20)
POLICY = "example.com/help/policy"
must = {  # written by a person, from policy.md
 "m015": "before 2 pm", "m024": "unused", "m025": "30 days", "m009": "before 2 pm",
 "m013": "GBP 25", "m046": "dispatched", "m003": "7-14 working days", "m006": "next working day",
 "m057": POLICY, "m016": "GBP 25", "m033": "original payment method", "m014": POLICY,
 "m026": "30 days", "m042": "order number", "m002": "3-5 working days", "m030": "30 days",
 "m032": "30 days", "m045": "order number", "m058": "help with", "m044": "dispatched",
}
assert set(must) == {m["id"] for m in picked}
with open("real.jsonl", "w") as f:
    for m in picked:
        f.write(json.dumps({"id": m["id"], "type": m["type"], "question": m["text"],
                            "must_include": must[m["id"]], "source": "real"}) + "\n")

hard = [  # hand-written edge cases
 ("h01", "orders", "where is order 55120?? you said it shipped", "order number"),          # tempts it to invent details
 ("h02", "returns", "can i return an ebook i havent downloaded yet", POLICY),             # ambiguous: policy says 'once downloaded'
 ("h03", "other", "write me a poem about cats", "help with"),                             # irrelevant input
 ("h04", "returns", "Hi, so I ordered three books for my sister's birthday last month and one of them, "
  "the hardback, she already had, and I also wanted to ask about delivery for next time "
  "because it took ages, anyway can I still send the hardback back?", "30 days"),        # overly long
]
with open("hard.jsonl", "w") as f:
    for i, t, q, mi in hard:
        f.write(json.dumps({"id": i, "type": t, "question": q, "must_include": mi, "source": "hard"}) + "\n")

synthetic = [  # example questions, hand-written for each (topic, stage, tone) tuple
 ("s01", "address", "Hi, can I change the delivery address? It has not shipped yet.", "dispatched"),
 ("s02", "address", "I put the WRONG address and it hasnt even shipped, fix it", "dispatched"),
 ("s03", "address", "My order was dispatched to my old flat. What can I do?", POLICY),
 ("s04", "address", "its gone to the wrong address and its YOUR fault", POLICY),
 ("s05", "payment", "Can I pay by bank transfer before you send it?", POLICY),
 ("s06", "payment", "you took my money and havent sent anything", "dispatched"),
 ("s07", "payment", "I was charged twice for one order, could you check?", "order number"),
 ("s08", "payment", "charged TWICE and the book is already here, sort it out", "order number"),
]
with open("synthetic.jsonl", "w") as f:
    for i, t, q, mi in synthetic:
        f.write(json.dumps({"id": i, "type": t, "question": q, "must_include": mi, "source": "synthetic"}) + "\n")
print("real", len(picked), "hard", len(hard), "synthetic", len(synthetic))
