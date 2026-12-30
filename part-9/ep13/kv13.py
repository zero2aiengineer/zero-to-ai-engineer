"""KV-cache memory arithmetic for SmolLM2, from config.json, checked against a real cache."""
import json, math, os
import torch
from huggingface_hub import hf_hub_download
from transformers import AutoModelForCausalLM, AutoTokenizer

def per_token(cfg, nbytes):
    head_dim = cfg["hidden_size"] // cfg["num_attention_heads"]
    return cfg["num_hidden_layers"] * cfg["num_key_value_heads"] * head_dim * 2 * nbytes

for m in ["HuggingFaceTB/SmolLM2-135M-Instruct", "HuggingFaceTB/SmolLM2-360M-Instruct"]:
    cfg = json.load(open(hf_hub_download(m, "config.json")))
    hd = cfg["hidden_size"] // cfg["num_attention_heads"]
    if "135M" in m:
        print(f"layers {cfg['num_hidden_layers']}  heads {cfg['num_attention_heads']}  "
              f"kv_heads {cfg['num_key_value_heads']}  head_dim {hd}")
        print(f"bf16: {cfg['num_hidden_layers']}*{cfg['num_key_value_heads']}*{hd}*2*2 = {per_token(cfg, 2)} bytes per token")
    else:
        print(f"360M model, bf16: {per_token(cfg, 2)} bytes per token")

print("paper, OPT-13B: 2*5120*40*2 =", 2 * 5120 * 40 * 2)

# check against a real cache built by Transformers (float32 here, so 4 bytes)
M = "HuggingFaceTB/SmolLM2-135M-Instruct"
cfg = json.load(open(hf_hub_download(M, "config.json")))
tok = AutoTokenizer.from_pretrained(M)
model = AutoModelForCausalLM.from_pretrained(M, dtype=torch.float32).eval()
ids = tok("Where is my order BK-1012? It has been ten days.", return_tensors="pt")
with torch.no_grad():
    cache = model(**ids, use_cache=True).past_key_values
n = ids["input_ids"].shape[1]
tensors = []
for layer in cache.layers:
    tensors += [layer.keys, layer.values]
total = sum(t.numel() * t.element_size() for t in tensors)
assert total // n == per_token(cfg, 4) and total % n == 0
print(f"real cache, fp32: {total // n} bytes per token")
print("# check:", n, "tokens,", len(tensors), "tensors of shape", tuple(tensors[0].shape), "; formula", per_token(cfg, 4))

# fragmentation: reserve the max length per request vs blocks of 16 tokens (arithmetic)
B = per_token(cfg, 2)
run = [json.loads(l) for l in open("bench_run2.jsonl")][0]      # one-at-a-time run
lens = [p + c for p, c in run["usage_each"]]
MAXLEN, BLOCK = cfg["max_position_embeddings"], 16
used = sum(lens) * B
reserved = len(lens) * MAXLEN * B
paged = sum(math.ceil(n / BLOCK) * BLOCK for n in lens) * B
print("tokens per request:", " ".join(map(str, lens)))
print(f"used           {used/1e6:8.2f} MB  (prompt + reply)")
print(f"reserve {MAXLEN}  {reserved/1e6:9.2f} MB  used {used/reserved:.2%}")
print(f"blocks of {BLOCK}   {paged/1e6:8.2f} MB  used {used/paged:.2%}")
GB = 1e9
avg = sum(lens) / len(lens)
print(f"requests per 1 GB: reserve {int(GB // (MAXLEN * B))}, blocks {int(GB // (math.ceil(avg / BLOCK) * BLOCK * B))}")
