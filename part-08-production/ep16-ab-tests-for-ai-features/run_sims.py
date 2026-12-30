"""Send the made-up users through the running service (both experiments)."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collections import Counter
from sim import run
for exp, seed in (("help-ab", 16), ("help-aa", 17)):
    t0 = time.perf_counter()
    got = run(exp, 5000, seed)
    print(exp, Counter(got), f"{time.perf_counter() - t0:.1f} s")
