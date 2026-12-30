"""The film's >>> lines, run for real (bf16 as loaded, CPU). Prints each expression's repr."""
import os, torch
os.environ["HF_HUB_OFFLINE"] = "1"
from transformers import AutoModelForCausalLM, AutoTokenizer
MODEL = os.environ["MODEL"]
tok = AutoTokenizer.from_pretrained(MODEL); model = AutoModelForCausalLM.from_pretrained(MODEL).eval()
SH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "shared/")
page = open(SH + "help/returns-books.md").read()
ids = tok(page * 20, return_tensors="pt").input_ids[:, :100]
def show(src, val): print(">>>", src); print(repr(val))
with torch.no_grad():
    out = model(ids, use_cache=True)
    c = out.cache
    show("ids.shape", ids.shape)
    show("type(c).__name__", type(c).__name__)
    show("len(c.layers)", len(c.layers))
    show("c.layers[0].keys.shape", c.layers[0].keys.shape)
    show("c.layers[0].values.shape", c.layers[0].values.shape)
    nxt = out.logits[:, -1:].argmax(-1)
    show("nxt.shape", nxt.shape)
    out2 = model(nxt, cache=c, use_cache=True)
    show("out2.cache.get_seq_length()", out2.cache.get_seq_length())
    cfg = model.config
    show("cfg.num_hidden_layers, cfg.num_attention_heads, cfg.num_key_value_heads, cfg.head_dim",
         (cfg.num_hidden_layers, cfg.num_attention_heads, cfg.num_key_value_heads, cfg.head_dim))
    per = 2 * 32 * 5 * 64 * 2
    show("2 * 32 * 5 * 64 * 2   # K and V, layers, kv heads, dims, bytes", per)
    show("per * 2000 / 1e6", per * 2000 / 1e6)
    show("2 * 32 * 15 * 64 * 2   # if all 15 heads kept K and V", 2 * 32 * 15 * 64 * 2)
    show("per * 2000 * 16 / 1e9   # 16 requests", per * 2000 * 16 / 1e9)
    show("model.dtype", model.dtype)
