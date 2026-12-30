"""Replays the REPL lines shown in the film through a real console, and
prints the before/after table and the bar heights. Timings: local, one machine."""
import code, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))
LINES = [
    "from statistics import mean",
    "from stats import pct, load",
    't = load("before")',
    "round(mean(t), 2)",
    "pct(t, 50), pct(t, 95), pct(t, 99)",
    "sum(x > 3 for x in t)",
]
con = code.InteractiveConsole()
for line in LINES:
    print(">>> " + line)
    con.push(line)

from statistics import mean
from stats import pct, load
print()
print(f"{'setup':8} {'first p50':>9} {'p95':>5} {'p99':>5} | {'total p50':>9} {'p95':>5} {'p99':>5} {'mean':>5}")
for name in ("before", "trim", "par", "stream"):
    f, t = load(name, "first"), load(name, "total")
    print(f"{name:8} {pct(f,50):9.2f} {pct(f,95):5.2f} {pct(f,99):5.2f} | "
          f"{pct(t,50):9.2f} {pct(t,95):5.2f} {pct(t,99):5.2f} {mean(t):5.2f}")
print()
print("sorted before totals:", [round(x, 2) for x in sorted(load("before"))])
