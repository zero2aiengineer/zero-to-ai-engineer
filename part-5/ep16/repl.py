# Replays the REPL lines shown on screen through Python's own console; each input after ">>> "
# (or "... ") with the real output below. errbars.py is run silently first for scores, n, p, se, ci.
import code, contextlib, io, runpy, sys
sys.path.insert(0, ".")
with contextlib.redirect_stdout(io.StringIO()):
    BASE = runpy.run_path("errbars.py")
SESSIONS = {
"wobble": ['import numpy as np', 'rng = np.random.default_rng(16)',
           'rng.binomial(50, 0.85, size=5) / 50'],
"spread": ['sets = rng.binomial(50, 0.85, 10_000) / 50',
           'np.percentile(sets, [2.5, 97.5])'],
"pass-rate": ['n = len(scores)', 'p = sum(scores) / n', 'scores[:12]', 'n, sum(scores), p'],
"std-error": ['import math, numpy as np', 'se = math.sqrt(p * (1 - p) / n)', 'round(se, 4)',
              'sd = float(np.std(scores, ddof=1))', 'round(sd / math.sqrt(n), 4)'],
"margin": ['from statistics import NormalDist', 'round(NormalDist().inv_cdf(0.975), 2)',
           'm = 1.96 * se', 'round(m, 3)'],
"interval": ['lo, hi = ci(0.85, 400)', 'round(lo, 3), round(hi, 3)'],
"fifty": ['lo, hi = ci(0.85, 50)', 'round(lo, 3), round(hi, 3)', 'round((hi - 0.85) * 100, 1)'],
"more-n": ['for k in (50, 100, 200, 400, 800):',
           '    lo, hi = ci(0.85, k)',
           '    print(k, round((hi - 0.85) * 100, 1))', ''],
"wilson": ['lo, hi = ci(19 / 20, 20)', 'round(lo, 3), round(hi, 3)',
           'import statsmodels.stats.proportion as sp',
           'lo, hi = sp.proportion_confint(', '    19, 20, method="wilson")', 'round(lo, 3), round(hi, 3)'],
}
rng_ns = None
for name, lines in SESSIONS.items():
    print(f"## {name}")
    ns = dict(BASE) if name != "spread" else rng_ns
    con = code.InteractiveConsole(locals=ns)
    more = False
    for line in lines:
        print("..." if more else ">>>", line)
        more = con.push(line)
    if name == "wobble": rng_ns = con.locals
    print()
