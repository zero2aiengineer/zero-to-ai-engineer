"""generate() with use_cache=True vs False, several lengths. Median of runs, local, one machine."""
import os, sys, json, torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common15 import *
name = os.environ["MODEL"]; dev = os.environ.get("DEV", "mps"); RUNS = int(os.environ.get("RUNS", 5))
tok, model = load(name, dev, torch.float32)
ids = tok.apply_chat_template(msgs(Q), add_generation_prompt=True, return_tensors="pt", return_dict=True).to(dev)
plen = ids["input_ids"].shape[1]
def gen(n, cache):
    return model.generate(**ids, max_new_tokens=n, min_new_tokens=n, do_sample=False, use_cache=cache)
for _ in range(2): gen(8, True); gen(8, False)
res = []
for n in [32, 64, 128, 256]:
    row = {"device": dev, "prompt": plen, "new": n}
    outs = {}
    for cache in [True, False]:
        ts = []
        for _ in range(RUNS):
            t, o = timed(dev, lambda: gen(n, cache)); ts.append(t)
        outs[cache] = o
        row["on" if cache else "off"] = round(med(ts), 3); row[("on" if cache else "off") + "_runs"] = [round(x, 3) for x in ts]
    row["same_tokens"] = bool(torch.equal(outs[True], outs[False]))
    row["first_diff"] = None if row["same_tokens"] else int((outs[True][0] != outs[False][0]).nonzero()[0])
    row["tok_s_on"] = round(n / row["on"], 1); row["tok_s_off"] = round(n / row["off"], 1)
    row["ms_tok_on"] = round(1000 * row["on"] / n, 1); row["ms_tok_off"] = round(1000 * row["off"] / n, 1)
    print(json.dumps({k: v for k, v in row.items() if not k.endswith("runs")}), flush=True); res.append(row)
json.dump(res, open(os.environ.get("OUT", "cache.json"), "w"), indent=1)
