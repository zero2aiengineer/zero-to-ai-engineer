"""Time one forward pass: draft vs target, and target checking 1 vs 5 vs 21 new tokens at once (with KV cache).
Median of 20 after warm-up. Local, one machine."""
import sys, os, json, statistics, torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common16 import *
from transformers import DynamicCache
dev = sys.argv[1]; dt = {"fp32": torch.float32, "fp16": torch.float16}[sys.argv[2]]
tok, target, draft = load(dev, dt)
ids = encode(tok, "returns", dev)["input_ids"]           # 90-token prompt
def step_ms(model, n_new):
    with torch.no_grad():
        cache = DynamicCache(config=model.config)
        model(ids, cache=cache, use_cache=True)  # prefill the cache
        new = torch.full((1, n_new), 42, device=dev)
        L = ids.shape[1]
        ts = []
        for i in range(25):
            sync(dev); t = time.perf_counter()
            model(new, cache=cache, use_cache=True)
            sync(dev); ts.append(time.perf_counter() - t)
            cache.crop(-n_new)                             # roll back, as assisted decoding does
        return round(statistics.median(ts[5:]) * 1000, 2)
r = {"device": dev, "dtype": sys.argv[2], "threads": torch.get_num_threads()}
r["draft_1"] = step_ms(draft, 1); r["target_1"] = step_ms(target, 1)
for n in (2, 3, 5, 9, 21): r[f"target_{n}"] = step_ms(target, n)
r["c"] = round(r["draft_1"] / r["target_1"], 2)
print(json.dumps(r))
