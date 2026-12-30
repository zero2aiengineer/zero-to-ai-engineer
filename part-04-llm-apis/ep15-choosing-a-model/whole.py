import time
from choose import TESTS, PRICES, grade, cost, pick
from pantry import send
def measure(m):
    ok = usd = secs = 0
    for t in TESTS:
        start = time.perf_counter()
        r = send(t["q"], m)
        secs += time.perf_counter() - start
        ok += grade(r.content[0].text, t["want"])
        usd += cost(m, r.usage)
    n = len(TESTS)
    return dict(model=m, score=ok / n, usd=usd / n,
                secs=round(secs / n, 1))
print(pick([measure(m) for m in PRICES]))
