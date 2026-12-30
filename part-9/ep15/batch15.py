"""Batch 1, 2, 4, 8, 16 Bookshop messages at once, left padding. Throughput vs per-request latency.
Median of runs, local, one machine."""
import os, sys, json, torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common15 import *
name = os.environ["MODEL"]; dev = os.environ.get("DEV", "mps"); RUNS = int(os.environ.get("RUNS", 5)); N = 64
tok, model = load(name, dev, torch.float32)
tok.padding_side = "left"
print("pad_token", repr(tok.pad_token), tok.pad_token_id, "eos", repr(tok.eos_token), file=sys.stderr)
rows = [json.loads(l) for l in open(SH + "messages.jsonl")]
seen, qs = set(), []
for r in rows:                          # 16 distinct messages, file order
    if r["text"].lower() not in seen: seen.add(r["text"].lower()); qs.append(r["text"])
    if len(qs) == 16: break
texts = [tok.apply_chat_template(msgs(q, page=False), add_generation_prompt=True, tokenize=False) for q in qs]
def enc(b): return tok(texts[:b], return_tensors="pt", padding=True, add_special_tokens=False).to(dev)
def gen(b, **kw): return model.generate(**enc(b), do_sample=False, **kw)
for _ in range(2): gen(4, max_new_tokens=8)
res = []
for b in [1, 2, 4, 8, 16]:
    e = enc(b); m = e["attention_mask"]
    real = int(m.sum()); slots = m.numel()
    t = med([timed(dev, lambda: gen(b, max_new_tokens=N, min_new_tokens=N))[0] for _ in range(RUNS)])
    ttft = med([timed(dev, lambda: gen(b, max_new_tokens=1))[0] for _ in range(RUNS)])
    # natural stop: up to 128 new tokens, each reply stops at its end-of-text token
    out = gen(b, max_new_tokens=128)
    new = out[:, e["input_ids"].shape[1]:]
    useful = []
    for row in new:
        ids_ = row.tolist(); eos = [i for i, x in enumerate(ids_) if x == tok.eos_token_id]
        useful.append(eos[0] + 1 if eos else len(ids_))
    r = dict(device=dev, batch=b, prompt_len=e["input_ids"].shape[1], real_prompt_tokens=real, prompt_slots=slots,
             pad_share=round(1 - real / slots, 3), secs_64=round(t, 3), ttft_ms=round(ttft * 1000, 1),
             tok_s_total=round(b * N / t, 1), tok_s_each=round(N / t, 1),
             steps_natural=new.shape[1], useful_new=sum(useful), slots_new=new.numel(),
             wasted_new_share=round(1 - sum(useful) / new.numel(), 3), lens=sorted(useful))
    print(json.dumps(r), flush=True); res.append(r)
json.dump(res, open(os.environ.get("OUT", "batch.json"), "w"), indent=1)
json.dump(qs, open("batch_prompts.json", "w"), indent=1)
