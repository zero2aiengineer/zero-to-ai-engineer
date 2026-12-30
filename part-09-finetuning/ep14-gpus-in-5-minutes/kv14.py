"""Real KV cache size for SmolLM2-360M-Instruct after a forward pass of 1000 tokens, bf16. Compared with the formula."""
import os, torch
os.environ["HF_HUB_OFFLINE"] = "1"
from transformers import AutoModelForCausalLM
name = "HuggingFaceTB/SmolLM2-360M-Instruct"
m = AutoModelForCausalLM.from_pretrained(name).eval()
c = m.config; T = 1000
ids = torch.randint(0, c.vocab_size, (1, T), generator=torch.Generator().manual_seed(14))
with torch.no_grad(): out = m(ids, use_cache=True)
pkv = out.past_key_values
tensors = []
for layer in pkv.layers: tensors += [layer.keys, layer.values]
real = sum(t.numel() * t.element_size() for t in tensors)
hd = c.hidden_size // c.num_attention_heads
per_tok = 2 * c.num_hidden_layers * c.num_key_value_heads * hd * 2
print("dtype", m.dtype, "layers", c.num_hidden_layers, "kv_heads", c.num_key_value_heads, "head_dim", hd)
print("formula bytes/token", per_tok, "x", T, "=", per_tok * T)
print("measured cache bytes", real, "shape", tuple(tensors[0].shape))
