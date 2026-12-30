# A made-up bot that truly passes 85% of questions, tested on fresh sets of 50.
import numpy as np
rng = np.random.default_rng(16)
rates = rng.binomial(50, 0.85, size=5) / 50
print(rates)
sets = rng.binomial(50, 0.85, 10_000) / 50
print(np.percentile(sets, [2.5, 97.5]))
