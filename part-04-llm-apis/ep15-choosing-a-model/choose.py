"""Choose a model: the cheapest one that passes the bar on a saved test set."""
import json, time
from pantry import ask, send

TESTS = [json.loads(s) for s in open("tests.jsonl")]
PRICES = {"model-a": (8.70, 43.50),  # made-up USD
          "model-b": (1.80, 9.00),  # per million
          "model-c": (0.62, 3.10)}  # (in, out)


def grade(reply, want):
    return reply.strip().lower() == want.lower()


def score(model):
    ok = 0
    for t in TESTS:
        got = ask(t["q"], model)
        ok += grade(got, t["want"])
    return ok / len(TESTS)


def cost(model, usage):
    p_in, p_out = PRICES[model]
    total = (usage.input_tokens * p_in
             + usage.output_tokens * p_out)
    return total / 1_000_000


def secs(model):
    start = time.perf_counter()
    for t in TESTS:
        ask(t["q"], model)
    took = time.perf_counter() - start
    return round(took / len(TESTS), 1)


def measure(m):
    ok = usd = took = 0
    for t in TESTS:
        start = time.perf_counter()
        r = send(t["q"], m)
        took += time.perf_counter() - start
        ok += grade(r.content[0].text, t["want"])
        usd += cost(m, r.usage)
    n = len(TESTS)
    return dict(model=m, score=ok / n, usd=usd / n,
                secs=round(took / n, 1))


def pick(rows, bar=0.9, max_secs=1.0):
    ok = [x for x in rows if x["score"] >= bar
          and x["secs"] <= max_secs]
    if not ok:
        return None
    return min(ok, key=lambda x: x["usd"])["model"]
