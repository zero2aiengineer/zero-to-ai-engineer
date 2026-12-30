from rag import embed, fit, ask


def trace(q, gold, fact):
    if gold is None:
        return "FP1 missing content"
    hits = embed(q, k=3)
    if gold not in [p for p, _ in hits]:
        return "FP2 missed the top ranked"
    kept = fit(hits)
    if gold not in kept:
        return "FP3 not in context"
    if fact not in ask(q, kept):
        return "FP4-7: read the reply"
    return "ok"


print(trace("Do you deliver on Sundays?", None, ""))
print(trace("How long does delivery to Spain take?",
            "delivery-international", "7-14"))
print(trace("How many days do I have to return a paperback?",
            "returns-books", "30 days"))
print(trace("How long does UK delivery take?", "delivery-uk", "3-5"))
