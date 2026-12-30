# A made-up bot that truly passes 80%: run 10,000 fake evals at each size, see the spread shrink.
import numpy as np
rng = np.random.default_rng(18)
for n in (25, 100, 400):
    rates = rng.binomial(n, 0.8, 10_000) / n
    lo, hi = np.percentile(rates, [2.5, 97.5])
    print(n, round(hi - lo, 3))
