import sys; sys.path.insert(0, ".")
from acl import db, embed, build, generate, logged_in
from qdrant_client.models import Filter, FieldCondition, MatchAny

AUDIENCES = {"customer": ["public"],
             "staff": ["public", "staff"]}

def for_user(user):               # user from login
    return Filter(must=[FieldCondition(
        key="audience",
        match=MatchAny(any=AUDIENCES.get(
            user.role, [])))])

def ask(q, user, k=2):
    hits = db.query_points("help", query=embed(q),
        query_filter=for_user(user), limit=k).points
    ids = [h.payload["id"] for h in hits]
    return generate(build(q, ids))

q = "Can I get a goodwill refund?"
print(ask(q, logged_in("ana")))   # example reply (local stub)
print(ask(q, logged_in("raj")))
