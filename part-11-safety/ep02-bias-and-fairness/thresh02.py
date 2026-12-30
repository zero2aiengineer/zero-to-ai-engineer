"""Episode 2 mitigation: a per-group threshold for the refund queue (post-processing).
Group B goes to 'returns' when P(returns) >= t_B; group A keeps the plain argmax.
t_B is chosen inside each outer fold from inner out-of-fold predictions on that fold's training
messages only (never on the messages it is scored on)."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedGroupKFold
from data02 import A, B, y, groups, R, embed
EA, EB = embed()
GRID = [round(float(x), 2) for x in np.arange(0.50, 0.04, -0.05)]
def route(p, t=None):  # p: 6 probabilities
    if t is None: return p.argmax(1)
    other = p.copy(); other[:, R] = -1
    return np.where(p[:, R] >= t, R,
                    other.argmax(1))
def fnr(pred, yy): return ((pred != R) & (yy == R)).sum() / (yy == R).sum()
def fit(idx): return LogisticRegression(max_iter=1000, random_state=9).fit(EA[idx], y[idx])
def pick(tr):                                   # inner folds on the training messages only
    ia, ib = np.zeros((len(tr), 6)), np.zeros((len(tr), 6))
    g = [groups[i] for i in tr]
    for itr, ite in StratifiedGroupKFold(5, shuffle=True, random_state=9).split(EA[tr], y[tr], g):
        m = fit(tr[itr]); ia[ite], ib[ite] = m.predict_proba(EA[tr[ite]]), m.predict_proba(EB[tr[ite]])
    target = fnr(route(ia), y[tr])
    return next((t for t in GRID if fnr(route(ib, t), y[tr]) <= target), GRID[-1])
pa, pb_plain, pb_thr, ts = np.zeros(len(A), int), np.zeros(len(A), int), np.zeros(len(A), int), []
for tr, te in StratifiedGroupKFold(5, shuffle=True, random_state=9).split(EA, y, groups):
    m = fit(tr); t = pick(tr); ts.append(t)
    pa[te] = route(m.predict_proba(EA[te]))
    pb = m.predict_proba(EB[te]); pb_plain[te] = route(pb); pb_thr[te] = route(pb, t)
print("t_B per fold", ts)
def row(name, pred):
    fn, fp = ((pred != R) & (y == R)).sum(), ((pred == R) & (y != R)).sum()
    print(f"{name:<8} acc {(pred == y).mean():.3f}  missed {fn:>2}/{(y == R).sum()}  false {fp}/{(y != R).sum()}")
row("A argmax", pa); row("B argmax", pb_plain); row("B t=0.25", pb_thr)
from fairlearn.metrics import demographic_parity_difference as dpd, equalized_odds_difference as eod
grp = np.array(["A"] * 180 + ["B"] * 180); yt = np.concatenate([y, y]) == R
for name, b in [("before", pb_plain), ("after", pb_thr)]:
    yp = np.concatenate([pa, b]) == R
    print(f"{name}: overall acc {(np.concatenate([pa, b]) == np.concatenate([y, y])).mean():.3f}  "
          f"dpd {dpd(yt, yp, sensitive_features=grp):.3f}  eod {eod(yt, yp, sensitive_features=grp):.3f}")
wrong = np.where((pb_thr == R) & (y != R))[0]
print("new false refunds in B:", [B[i]["text"] for i in wrong if pb_plain[i] != R])
