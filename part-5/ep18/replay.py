# Replays the REPL lines shown on screen through Python's own console; real output below each input.
import code, contextlib, io, runpy, sys
sys.path.insert(0, ".")
with contextlib.redirect_stdout(io.StringIO()):
    BASE = runpy.run_path("sizes.py")
SESSIONS = {
"wobble": ['import numpy as np', 'rng = np.random.default_rng(18)',
           'rng.binomial(10, 0.8, size=5) / 10'],
"stakes": ['sets = rng.binomial(10, 0.8, 10_000) / 10',
           'np.percentile(sets, [2.5, 97.5])'],
"margin": ['round(margin(0.8, 10), 3)', 'round(margin(0.8, 100), 3)', 'round(margin(0.8, 1000), 3)'],
"guess": ['for p in (0.5, 0.7, 0.8, 0.9, 0.95):', '    print(p, round(p * (1 - p), 4))', ''],
"solve": ['p, m = 0.8, 0.05', 'n = 1.96**2 * p * (1 - p) / m**2', 'round(n, 2)',
          'math.ceil(n)', 'round(margin(p, 246), 4)'],
"table": ['for m in (0.10, 0.05, 0.03, 0.02, 0.01):', '    print(m, cases_needed(0.8, m))', '',
          'cases_needed(0.5, 0.05)'],
"simulate": ['import numpy as np', 'rng = np.random.default_rng(18)',
             'for n in (25, 100, 400):', '    rates = rng.binomial(n, 0.8, 10_000) / n',
             '    lo, hi = np.percentile(rates, [2.5, 97.5])', '    print(n, round(hi - lo, 3))', '',
             'for n in (25, 100, 400):', '    print(n, round(2 * margin(0.8, n), 3))', ''],
"check": ['import numpy as np', 'rng = np.random.default_rng(246)',
          'rates = rng.binomial(246, 0.8, 10_000) / 246',
          'm = 1.96 * np.sqrt(rates * (1 - rates) / 246)',
          'hit = np.abs(rates - 0.8) <= m', 'round(float(hit.mean()), 3)'],
"compare": ['from statistics import NormalDist', 'z = NormalDist().inv_cdf',
            'round(z(0.975), 2), round(z(0.80), 2)',
            'n = (z(0.975) + z(0.80))**2 * (1/9) / 0.03**2', 'round(n)'],
}
for name, lines in SESSIONS.items():
    print(f"## {name}")
    ns = dict(BASE) if name != "stakes" else keep
    con = code.InteractiveConsole(locals=ns)
    more = False
    for line in lines:
        print("..." if more else ">>>", line)
        more = con.push(line)
    if name == "wobble": keep = con.locals
    print()
