from fit import ranked, for_customers, per_day
from tokens import count
from bot import ask, build

q = "What does error BK-1042 mean?"
docs = for_customers(ranked(q))  # best first
# retrieval (top 2) or long context (all of them)
for k in (2, len(docs)):
    n = count(build(q, docs[:k]))
    print(k, n, per_day(n))  # made-up price
print(ask(q, docs))  # example reply (local stub)
