"""Time ONE new token at several context lengths: with the cache (1 token in) vs without (all tokens in).
Also prefill (whole prompt, one pass) vs decode (per token). Median of runs, local, one machine."""
import os, sys, json, torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common15 import *
from transformers import DynamicCache
name = os.environ["MODEL"]; dev = os.environ.get("DEV", "mps"); RUNS = int(os.environ.get("RUNS", 7))
tok, model = load(name, dev, torch.float32)
text = open(SH + "help/returns-books.md").read() + open(SH + "help/damaged.md").read()
ids = tok(text * 80, return_tensors="pt").input_ids.to(dev)
res = []
@torch.no_grad()
def one(L):
    x = ids[:, :L + 1]
    # without cache: run all L+1 tokens to get the next one
    off = med([timed(dev, lambda: model(x, use_cache=False))[0] for _ in range(RUNS)])
    # prefill: L tokens in one pass, filling a cache
    def pre():
        c = DynamicCache(config=model.config); model(x[:, :L], cache=c, use_cache=True); return c
    pref = med([timed(dev, pre)[0] for _ in range(RUNS)])
    # with cache: 1 new token, cache already holds L
    ts = []
    for _ in range(RUNS):
        c = pre()
        ts.append(timed(dev, lambda: model(x[:, L:L + 1], cache=c, use_cache=True))[0])
    on = med(ts)
    return dict(device=dev, context=L, step_off_ms=round(off * 1000, 1), step_on_ms=round(on * 1000, 1),
                prefill_ms=round(pref * 1000, 1), prefill_tok_s=round(L / pref), ratio=round(off / on, 1))
for _ in range(3): one(64)
for L in [128, 256, 512, 1024, 2048]:
    r = one(L); print(json.dumps(r), flush=True); res.append(r)
json.dump(res, open(os.environ.get("OUT", "step.json"), "w"), indent=1)
