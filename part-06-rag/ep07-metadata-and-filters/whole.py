import sys; sys.path.insert(0, ".")
from helpdb import *

archived = FieldCondition(key="status",
    match=MatchValue(value="archived"))
public = FieldCondition(key="audience",
    match=MatchValue(value="public"))
recent = FieldCondition(key="updated",
    range=DatetimeRange(gte="2026-01-01T00:00:00Z"))
safe = Filter(must=[public, recent],
              must_not=[archived])

def ask(q, flt=safe, k=2):
    hits = db.query_points("help", query=embed(q),
        query_filter=flt, limit=k).points
    ids = [h.payload["id"] for h in hits]
    print("pages:", ids)
    return generate(augment(q, ids))

print(ask("Who pays postage when I return a book?"))
print(ask("Can you refund me without a manager?"))
