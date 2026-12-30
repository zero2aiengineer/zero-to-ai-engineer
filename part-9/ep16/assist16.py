"""Plain greedy generate vs assisted generation (360M target, 135M assistant). Median of RUNS after warm-up.
Counts forward passes of each model with hooks. Local, one machine."""
import sys, os, json, statistics, torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common16 import *
dev = sys.argv[1]; dt = {"fp32": torch.float32, "fp16": torch.float16}[sys.argv[2]]
RUNS, N = int(os.environ.get("RUNS", 5)), 64
torch.manual_seed(0)
tok, target, draft = load(dev, dt)
calls = {"t": 0, "d": 0}
target.register_forward_hook(lambda m, i, o: calls.__setitem__("t", calls["t"] + 1))
draft.register_forward_hook(lambda m, i, o: calls.__setitem__("d", calls["d"] + 1))
same_tok = AutoTokenizer.from_pretrained(DRAFT).get_vocab() == tok.get_vocab()
res = {"device": dev, "dtype": sys.argv[2], "same_vocab": same_tok, "threads": torch.get_num_threads(), "prompts": {}}
def run(ids, **kw):
    calls["t"] = calls["d"] = 0
    sync(dev); t0 = time.perf_counter()
    out = target.generate(**ids, max_new_tokens=N, do_sample=False, **kw)
    sync(dev); return time.perf_counter() - t0, out, dict(calls)
# HF reads the draft length from the assistant's generation_config (defaults: 20 tokens, constant, confidence 0.4)
modes = {"plain": ({}, None), "assisted": ({"assistant_model": draft}, None),
         "assisted_k4": ({"assistant_model": draft}, dict(num_assistant_tokens=4, num_assistant_tokens_schedule="constant", assistant_confidence_threshold=0.0))}
DEF = {k: getattr(draft.generation_config, k) for k in ["num_assistant_tokens", "num_assistant_tokens_schedule", "assistant_confidence_threshold"]}
for key in PROMPTS:
    ids = encode(tok, key, dev); plen = ids["input_ids"].shape[1]
    r = {"prompt_tokens": plen}
    outs = {}
    for m, (kw, gc) in modes.items():
        for k, v in DEF.items(): setattr(draft.generation_config, k, v)
        if gc:
            for k, v in gc.items(): setattr(draft.generation_config, k, v)
        for _ in range(2): run(ids, **kw)      # warm-up
        ts = []
        for _ in range(RUNS):
            t, out, c = run(ids, **kw); ts.append(t)
        n = out.shape[1] - plen; med = statistics.median(ts)
        outs[m] = out[0, plen:].tolist()
        r[m] = {"new_tokens": n, "median_s": round(med, 3), "tok_s": round(n / med, 1), "runs": [round(x, 3) for x in ts],
                "target_passes": c["t"], "draft_passes": c["d"]}
    r["identical"] = {m: outs[m] == outs["plain"] for m in modes}
    r["speedup"] = round(r["plain"]["median_s"] / r["assisted"]["median_s"], 2)
    r["speedup_k4"] = round(r["plain"]["median_s"] / r["assisted_k4"]["median_s"], 2)
    r["reply"] = tok.decode(outs["plain"], skip_special_tokens=True)
    print(key, json.dumps({k: v for k, v in r.items() if k != "reply"}), flush=True)
    res["prompts"][key] = r
print("assistant num_assistant_tokens after run:", draft.generation_config.num_assistant_tokens,
      draft.generation_config.num_assistant_tokens_schedule, draft.generation_config.assistant_confidence_threshold)
json.dump(res, open(f"assist_{dev}_{sys.argv[2]}_{os.environ.get('TAG','run1')}.json", "w"), indent=1)
