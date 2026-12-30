from stages import ms, embed_query, vector_search
from stages import rerank, docs, count, build
from cost import per_day  # made-up prices
q = "How many days do I have to return a paperback?"
v = embed_query(q)
top = vector_search(v)
print("embed  ", ms(lambda: embed_query(q)), "ms")
print("search ", ms(lambda: vector_search(v)), "ms")
print("rerank ", ms(lambda: rerank(q, top)), "ms")
t = count(build(q, docs(q, k=2)))
print("tokens ", t, "USD/day", per_day(t))
