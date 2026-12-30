"""Replay every REPL line shown in Production #16 against ab.db and the
running helper. The live asks for C001 run last so they do not touch the
results above them (they add one customer to help-ab after the analysis)."""
import code, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(HERE)
LINES = [
    "# --- hook: one of 2,000 simulated A/A tests",
    "from plan import PLAN; PLAN['primary'], PLAN['users']",
    "from peek import aa_runs, look, false_wins, by_day",
    "pv, lift = aa_runs()",
    "look(pv, lift, run=77, day=2)",
    "look(pv, lift, run=77, day=14)",
    "# --- assign",
    "from assign import variant",
    "variant('help-ab', 'C001')",
    "[variant('help-ab', 'C001') for _ in range(3)]",
    "variant('help-ab', 'C002'), variant('help-ab', 'C003')",
    "# --- per request (wrong) vs per user",
    "import random; random.seed(1)",
    "[random.choice('AB') for _ in range(4)]",
    "from collections import Counter",
    "ids = [f'U{i:05d}' for i in range(5000)]",
    "Counter(variant('help-ab', u) for u in ids)",
    "from abtest import srm, sample_size, results, ztest, guardrails",
    "srm(2542, 2458)",
    "# --- sample size",
    "sample_size(p=0.60, delta=0.04)",
    "from scipy.stats import norm",
    "k = 2 * (norm.ppf(0.975) + norm.ppf(0.80)) ** 2",
    "round(float(k), 1)",
    "sample_size(p=0.60, delta=0.02)",
    "# --- results",
    "import sqlite3; db = sqlite3.connect('ab.db')",
    "r = results(db, 'help-ab')",
    "r",
    "round(1546 / 2542, 3), round(1605 / 2458, 3)",
    "t = ztest(*r['A'], *r['B'])",
    "t['diff'], t['ci']",
    "t['z'], t['p']",
    "round(float(2 * norm.sf(3.28)), 4)   # same p, via scipy",
    "# --- guardrails",
    "for v, g in guardrails(db, 'help-ab').items():",
    "    print(v, *g)",
    "",
    "ztest(19, 2542, 32, 2458)['p']   # complaints",
    "g = guardrails(db, 'help-ab')",
    "round(g['B'][0] / g['A'][0] - 1, 2)   # cost",
    "round(g['B'][1] / g['A'][1] - 1, 2)   # p95",
    "# --- A/A through the real service",
    "aa = results(db, 'help-aa')",
    "aa",
    "ztest(*aa['A'], *aa['B'])['p']",
    "# --- peeking",
    "false_wins(pv)",
    "by_day(pv)",
    "# --- live asks (run last)",
    "from client import ask",
    "v = lambda: ask('C001', 'Gift card?')['variant']",
    "[v() for _ in range(3)]",
    "ask('C001', 'Can I return a book?')['reply']",
]
con = code.InteractiveConsole()
more = False
for line in LINES:
    print(("... " if more else ">>> ") + line)
    more = con.push(line)
