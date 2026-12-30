import json, random
from checks import failed
from wilson import wilson
from rules import verdict
L = [json.loads(x) for x in open("logs_ep24.jsonl")]
def sample(d, share=0.10):
    day = [t for t in L if t["day"] == d]
    rng = random.Random("ep24-" + d)
    return rng.sample(day, k=round(share*len(day)))
for d in dict.fromkeys(t["day"] for t in L):
    s = sample(d)
    k, n = sum(not failed(t) for t in s), len(s)
    lo, hi = wilson(k, n)
    r = f"{k/n:.1%} {lo:.1%}-{hi:.1%}"
    print(d, n, r, verdict(lo, hi))
