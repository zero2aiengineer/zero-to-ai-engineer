import json
from statistics import median, quantiles as qs
L = json.load(open("runs_ep22.json"))
PRICE = {"A": (0.62, 3.1), "B": (1.8, 9.0)}  # made-up
def usd(r, v):
    i, o = PRICE[v]
    return (r["in"] * i + r["out"] * o) / 1e6
def p95(xs):
    return qs(xs, n=100, method="inclusive")[94]
for v in "AB":
    R = L[v]; t = [r["secs"] for r in R]
    ok = sum(r["pass"] for r in R)
    k = 1000 * sum(usd(r, v) for r in R) / ok
    print(v, f"{ok/len(R):.0%} USD {k:.2f}/1k ok",
          f"p50 {median(t):.2f}s p95 {p95(t):.2f}s")
