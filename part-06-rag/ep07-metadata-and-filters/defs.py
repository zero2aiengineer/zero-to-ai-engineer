# Code cards from RAG #7, run in this order by replay.py (not shown as REPL).
CARDS = {
 "drop": '''archived = FieldCondition(key="status",
    match=MatchValue(value="archived"))
old = Filter(must_not=[archived])''',
 "public": '''public = FieldCondition(key="audience",
    match=MatchValue(value="public"))
pub = Filter(must=[public])''',
 "staff": '''either = FieldCondition(key="audience",
    match=MatchAny(any=["public", "staff"]))
team = Filter(must=[either])''',
 "fresh": '''recent = FieldCondition(key="updated",
    range=DatetimeRange(gte="2026-01-01T00:00:00Z"))
new = Filter(must=[recent])''',
 "combine": '''safe = Filter(must=[public, recent],
              must_not=[archived])''',
 "after": '''def rank_then_filter(q, k=3):
    hits = db.query_points("help",
        query=embed(q), limit=k).points
    return [h.payload["id"] for h in hits
            if h.payload["status"] != "archived"]''',
 "during": '''def filter_then_rank(q, k=3):
    hits = db.query_points("help",
        query=embed(q), query_filter=old,
        limit=k).points
    return [h.payload["id"] for h in hits]''',
}
