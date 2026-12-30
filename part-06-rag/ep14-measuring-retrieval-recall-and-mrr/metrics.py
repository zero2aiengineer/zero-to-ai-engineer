# recall@k and reciprocal rank, in plain Python.
import json

def load(path="questions.jsonl"):
    return [json.loads(line) for line in open(path)]

def rank(results, gold):
    for r, page in enumerate(results, 1):
        if page in gold:
            return r
    return None

def recall_at_k(results, gold, k):
    found = set(results[:k]) & set(gold)
    return len(found) / len(gold)

def rr(results, gold):
    r = rank(results, gold)
    return 1 / r if r else 0

def mean(xs):
    return sum(xs) / len(xs)

qs = load()

def ranks(search):
    out = []
    for d in qs:
        r = search(d["question"])
        out.append(rank(r, d["gold"]))
    return out

def recall(search, k):
    return mean([recall_at_k(search(d["question"]), d["gold"], k)
                 for d in qs])

def mrr(search):
    return mean([rr(search(d["question"]), d["gold"])
                 for d in qs])
