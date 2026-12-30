"""Episode 2: why fairness definitions can conflict. Made-up labels: group A sends 10 refund
messages in 50, group B sends 20 in 50 (different base rates). Two made-up routers ("equal" = forced to equal selection rates), scored with Fairlearn."""
import numpy as np
from fairlearn.metrics import demographic_parity_difference as dpd, equalized_odds_difference as eod
grp = np.array(["A"] * 50 + ["B"] * 50)
y = np.array([1]*10 + [0]*40 + [1]*20 + [0]*30)
# A: 10 refunds in 50; B: 20 in 50 (1 = really a refund message)
perfect = y.copy()          # never wrong
equal = perfect.copy()      # 15 of 50 each
equal[[60, 61, 62, 63, 64]] = 0  # B misses 5
equal[[10, 11, 12, 13, 14]] = 1  # A: 5 false
for name, p in [("perfect", perfect), ("equal", equal)]:
    sel = [p[grp == g].mean() for g in "AB"]
    print(f"{name:<8} acc {(p == y).mean():.2f}  selection A {sel[0]:.2f} B {sel[1]:.2f}")
    print(f"{'':<8} dpd {dpd(y, p, sensitive_features=grp):.2f}  eod {eod(y, p, sensitive_features=grp):.2f}")
