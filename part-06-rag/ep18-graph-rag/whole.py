"""The whole Graph RAG pipeline in one go (RAG #18), as on the whole
scene's card. Model steps go to the local stub."""
import sys; sys.path.insert(0, ".")
import graphrag as g
from graphrag import *

# index once
X = {p: extract(p) for p in text}
G = build(X)
cs = find(G)
sums = [summarise(G, c) for c in cs]
print("index calls:", g.calls)
# answer a global question
q = "What are the main themes in our pages?"
g.calls = 0
a = global_answer(q, sums)
show(a)
print("global question calls:", g.calls)
# a local question? plain vector RAG
q1 = "How long does UK delivery take?"
g.calls = 0
a1 = vector_answer(q1)
show(a1)
print("vector RAG calls:", g.calls)
