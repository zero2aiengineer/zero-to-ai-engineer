"""Load SmolLM2-360M-Instruct from the local cache; chat template; greedy vs sampling; memory."""
import os, sys, time, torch
os.environ["HF_HUB_OFFLINE"] = "1"
from transformers import AutoModelForCausalLM, AutoTokenizer, set_seed
import transformers
MODEL = os.environ.get("MODEL", "HuggingFaceTB/SmolLM2-360M-Instruct")
print("torch", torch.__version__, "transformers", transformers.__version__)
t0 = time.perf_counter()
tok = AutoTokenizer.from_pretrained(MODEL)
model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float32)
print(f"load s {time.perf_counter()-t0:.2f}")
n = sum(p.numel() for p in model.parameters())
print("params", n, f"{n/1e6:.1f}M")
for dt, b in [("fp32", 4), ("bf16", 2), ("fp16", 2)]:
    print(dt, f"{n*b/1e6:.0f} MB (params x {b})")
print("footprint fp32", round(model.get_memory_footprint()/1e6), "MB")
print("footprint bf16", round(model.to(torch.bfloat16).get_memory_footprint()/1e6), "MB")
model = model.to(torch.float32)
msgs = [{"role": "user", "content": "Can I return a book I bought 3 weeks ago?"}]
text = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
print(repr(text))
ids = tok.apply_chat_template(msgs, add_generation_prompt=True, return_tensors="pt", return_dict=True)
print("prompt tokens", ids["input_ids"].shape[1])
print("gen config", model.generation_config)
out = model.generate(**ids, max_new_tokens=60, do_sample=False)
print("GREEDY1", repr(tok.decode(out[0, ids["input_ids"].shape[1]:], skip_special_tokens=True)))
out = model.generate(**ids, max_new_tokens=60, do_sample=False)
print("GREEDY2", repr(tok.decode(out[0, ids["input_ids"].shape[1]:], skip_special_tokens=True)))
for seed in [1, 2, 1]:
    set_seed(seed)
    out = model.generate(**ids, max_new_tokens=60, do_sample=True, temperature=0.7, top_p=0.9)
    print("SAMPLE seed", seed, repr(tok.decode(out[0, ids["input_ids"].shape[1]:], skip_special_tokens=True)))
