from find import terms, parts, bm25
from context import context
from bot import ask

# context per chunk, whole page in view
ctxd = []
for chunk in parts:
    note = context(terms, chunk)
    ctxd.append(note + "\n\n" + chunk)

q = "How long does standard UK delivery take?"
hits = bm25(q, ctxd)
print(hits)
print(ask(q, hits))  # example reply
