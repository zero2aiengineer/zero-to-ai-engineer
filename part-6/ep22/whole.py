from notes import search, meaning
from rag import generate, prompt, cites
from evaluate import report

print(report(meaning))  # the eval picked it


def ask(q, k=3):
    hits = search(q, k, how=meaning)
    reply = generate(prompt(q, hits))
    bad = [c for c in cites(reply) if c not in hits]
    return reply, bad


print(ask("How do I fuse BM25 and cosine scores?"))
