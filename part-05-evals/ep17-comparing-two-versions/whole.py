import json
from statistics import stdev, correlation
R = json.load(open("results_ep17.json"))
old, new = R["old"], R["new"]
assert old.keys() == new.keys()
a = [old[i] for i in sorted(old)]
b = [new[i] for i in sorted(old)]
d = [y - x for x, y in zip(a, b)]
def se(xs): return stdev(xs) / len(xs) ** 0.5
m, s = sum(d) / len(d), se(d)
lo, hi = m - 1.96 * s, m + 1.96 * s
print(f"change {m:+.3f}, CI {lo:+.3f} to {hi:+.3f}")
print(f"SE {s:.3f}, corr {correlation(a, b):.2f}")
print("better" if lo > 0 else "not proven better")
