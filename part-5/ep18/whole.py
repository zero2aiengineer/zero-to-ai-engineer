import math
import numpy as np
def margin(p, n, z=1.96):
    return z * math.sqrt(p * (1 - p) / n)
def cases_needed(p, m, z=1.96):
    return math.ceil(z**2 * p * (1 - p) / m**2)
n = cases_needed(0.8, 0.05)
print(n, round(margin(0.8, n), 3))
rng = np.random.default_rng(18)
for n in (25, 100, 400):
    rates = rng.binomial(n, 0.8, 10_000) / n
    lo, hi = np.percentile(rates, [2.5, 97.5])
    print(n, round(hi - lo, 3))
