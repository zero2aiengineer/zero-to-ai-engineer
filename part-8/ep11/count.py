"""30 requests during a made-up primary outage, breaker off then on (Production #11)."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from client import ask, outage, config, stats

for on in (False, True):
    config(reset=True, breaker=on, route=False)
    outage("primary", 529)
    outage("backup", "ok")
    before, t0 = stats("primary"), time.perf_counter()
    sources = [ask("Where is BK-1003?")[1]["source"] for _ in range(30)]
    calls = stats("primary") - before
    secs = time.perf_counter() - t0
    print(f"breaker {'on ' if on else 'off'}: {calls:2d} primary calls, "
          f"{secs:4.1f} s, backup answered {sources.count('backup')}/30")
outage("primary", "ok")
config(reset=True, breaker=True)
