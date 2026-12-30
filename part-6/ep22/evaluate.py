"""Retrieval eval: 10 labelled questions, recall@k and MRR."""
import json
from notes import search, keyword, meaning, hybrid

qs = [json.loads(line) for line in open("evalset.jsonl")]


def rank(results, gold):
    for r, cid in enumerate(results, 1):
        if cid in gold:
            return r
    return None


def recall_at_k(results, gold, k):
    found = set(results[:k]) & set(gold)
    return len(found) / len(gold)


def rr(results, gold):
    r = rank(results, gold)
    return 1 / r if r else 0


def mean(xs):
    return round(sum(xs) / len(xs), 3)


def report(how, k=3):
    runs = [(search(d["q"], k=99, how=how), d["gold"])
            for d in qs]
    return {f"recall@{k}": mean([recall_at_k(r, g, k)
                                 for r, g in runs]),
            "mrr": mean([rr(r, g) for r, g in runs])}


def ranks(how):
    return [rank(search(d["q"], k=99, how=how), d["gold"])
            for d in qs]
