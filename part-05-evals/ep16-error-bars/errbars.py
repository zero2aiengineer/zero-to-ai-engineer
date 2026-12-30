import json, math
data = json.load(open("scores_ep16.json"))
scores = data["scores"]
n = len(scores)
p = sum(scores) / n              # pass rate
se = math.sqrt(p * (1 - p) / n)  # standard error
def ci(p, n, z=1.96):            # 95% interval
    m = z * math.sqrt(p * (1 - p) / n)
    return p - m, p + m
lo, hi = ci(p, n)
print(f"pass rate {p:.1%}, n={n}")
print(f"95% CI {lo:.1%} to {hi:.1%}")
print(f"report: {p:.1%} ± {(hi-p)*100:.1f} points")
