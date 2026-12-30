"""Quantise real MiniLM weights to 4 bits with our own code; measure size and error."""
import os, sys, torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ["HF_HUB_OFFLINE"] = "1"
from transformers import AutoModel
from q4 import ABSMAX, nf4_style_levels, quantise, dequantise, size, err
model = AutoModel.from_pretrained("sentence-transformers/all-MiniLM-L6-v2")
W = model.encoder.layer[0].intermediate.dense.weight.detach()
print("W", tuple(W.shape), W.numel(), "fp32 bytes", W.numel() * 4)
print("nf4-style levels", [round(v, 3) for v in nf4_style_levels().tolist()])
for name, lv in (("absmax", ABSMAX), ("nf4-style", nf4_style_levels())):
    p, s = quantise(W, lv)
    D = dequantise(p, s, lv).reshape(W.shape)
    print(name, "bytes", size(p, s), "ratio", round(W.numel() * 4 / size(p, s), 2),
          "mean abs err", round((W - D).abs().mean().item(), 5), "rel", err(W, D))
print("W mean abs", round(W.abs().mean().item(), 5), "std", round(W.std().item(), 5))
try:
    import bitsandbytes.functional as F
    bn = F.get_4bit_type("nf4", device="cpu")
    print("bnb nf4 max diff vs ours", round((bn.sort().values - nf4_style_levels()).abs().max().item(), 5))
except Exception as e:
    print("bnb not checked", type(e).__name__)
