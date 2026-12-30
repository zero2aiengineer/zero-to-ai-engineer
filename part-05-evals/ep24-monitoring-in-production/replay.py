"""Replay each scene's REPL lines through code.InteractiveConsole and print
exactly what Python shows. Data: logs_ep24.jsonl (a made-up week of example
traces, written by make_logs.py) and the checks/wilson/rules modules."""
import code, io, contextlib, sys
sys.path.insert(0, ".")
SCENES = {
 "log": ['import json',
  'LOG = "logs_ep24.jsonl"',
  'L = [json.loads(x) for x in open(LOG)]',
  'len(L)',
  't = L[3866]',
  't["id"], t["day"], t["time"], t["version"]',
  't["question"]',
  't["reply"]'],
 "otel": ['t["in"], t["out"]'],
 "sample": ['import random',
  'def sample(d, share=0.10):\n    day = [t for t in L if t["day"] == d]\n    rng = random.Random("ep24-" + d)\n    return rng.sample(day, k=round(share*len(day)))\n',
  'len([x for x in L if x["day"] == "Thu"])',
  's = sample("Thu")',
  'len(s)',
  't in s'],
 "checks": ['from checks import failed',
  'failed(t)',
  'failed(L[0])'],
 "rate": ['bad = [x for x in s if failed(x)]',
  'k, n = len(s) - len(bad), len(s)',
  'k, n',
  'round(k / n, 3)',
  'from wilson import wilson',
  'lo, hi = wilson(k, n)',
  'round(lo, 3), round(hi, 3)'],
 "alert": ['from rules import verdict',
  'verdict(lo, hi)', 'verdict(0.80, 0.926)', 'verdict(0.905, 0.982)'],
 "look": ['from collections import Counter',
  'sat = [x for x in sample("Sat") if failed(x)]',
  'len(sat)',
  'Counter(x["version"] for x in sat)',
  'Counter(x["version"] for x in sample("Sat"))'],
 "group": ['from collections import Counter','bad = [x for d in ("Thu", "Fri")\n       for x in sample(d) if failed(x)]\n',
  'len(bad)',
  'Counter(c for x in bad for c in failed(x))',
  'for c in ("no_status", "right_days"):\n    qs = Counter(x["question"] for x in bad\n                 if c in failed(x))\n    print(c, qs.most_common(1))\n'],
}
con = code.InteractiveConsole()
for name, lines in SCENES.items():
    print(f"## {name}")
    for src in lines:
        for i, l in enumerate(src.split("\n")):
            if l or i == 0:
                print((">>> " if i == 0 else "... ") + l)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            more = False
            for l in src.split("\n"):
                more = con.push(l)
            if more: con.push("")
        print(buf.getvalue(), end="")
