"""What the KV cache stores: config numbers and real past_key_values tensors (SmolLM2-360M)."""
import os, torch
os.environ["HF_HUB_OFFLINE"] = "1"
from transformers import AutoModelForCausalLM, AutoTokenizer, AutoConfig
MODEL = os.environ["MODEL"]
c = AutoConfig.from_pretrained(MODEL)
hd = getattr(c, "head_dim", None) or c.hidden_size // c.num_attention_heads
print("layers", c.num_hidden_layers, "heads", c.num_attention_heads, "kv_heads", c.num_key_value_heads, "head_dim", hd, "hidden", c.hidden_size, "max_pos", c.max_position_embeddings, "dtype", c.torch_dtype)
per_tok = 2 * c.num_hidden_layers * c.num_key_value_heads * hd
print("numbers per token", per_tok, "bytes bf16", per_tok*2, "fp32", per_tok*4)
tok = AutoTokenizer.from_pretrained(MODEL)
model = AutoModelForCausalLM.from_pretrained(MODEL).eval()
print("model dtype", model.dtype)
text = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "shared/help/returns-books.md")).read()
ids = tok(text * 60, return_tensors="pt").input_ids
for L in [1, 100, 500, 1000, 2000]:
    with torch.no_grad():
        out = model(ids[:, :L], use_cache=True)
    pkv = out.past_key_values
    print("type", type(pkv).__name__) if L == 1 else None
    try:
        layers = pkv.layers; k0 = layers[0].keys; v0 = layers[0].values
        tensors = [t for l in layers for t in (l.keys, l.values)]
    except AttributeError:
        k0, v0 = pkv[0]; tensors = [t for kv in pkv for t in kv]
    nb = sum(t.numel() * t.element_size() for t in tensors)
    print(f"L={L} nlayers={len(tensors)//2} key0 {tuple(k0.shape)} {k0.dtype} total_bytes {nb} MB {nb/1e6:.2f} per_tok {nb/L:.0f}")
