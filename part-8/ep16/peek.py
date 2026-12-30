"""SIMULATED A/A tests (made-up users, no service): A and B are identical,
true resolved rate 0.60 for both. Look at the z-test every day for 14 days."""
import numpy as np
from abtest import ztest


def aa_runs(runs=2000, days=14, per_day=179, p=0.60, seed=16):
    rng = np.random.default_rng(seed)
    a = rng.binomial(per_day, p, size=(runs, days)).cumsum(axis=1)
    b = rng.binomial(per_day, p, size=(runs, days)).cumsum(axis=1)
    n = per_day * np.arange(1, days + 1)
    pv = np.array([[ztest(a[r, d], n[d], b[r, d], n[d])["p"]
                    for d in range(days)] for r in range(runs)])
    return pv, (b - a) / n        # p-value and B - A, if you looked that day


def look(pv, lift, run, day):
    return {"B - A": round(float(lift[run, day - 1]), 3),
            "p": round(float(pv[run, day - 1]), 3)}


def false_wins(pv):
    """Share of A/A tests called a 'win' (p < 0.05)."""
    return {"day 14 only": round(float((pv[:, -1] < 0.05).mean()), 3),
            "every day": round(float((pv < 0.05).any(axis=1).mean()), 3)}


def by_day(pv):
    """Share that had 'won' at least once by day 1, 2, ... 14."""
    return [round(float((pv[:, :d] < 0.05).any(axis=1).mean()), 2)
            for d in range(1, pv.shape[1] + 1)]
