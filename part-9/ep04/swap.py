"""One base model in memory, two saved adapters swapped in and out. Local, one machine (CPU)."""
import hashlib, sys, time, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import torch
from safetensors.torch import load_file
from transformers import AutoModel, AutoTokenizer
from common import BASE, ROUTES, LOOKUPS, Router, add_adapters

def base_hash(model):
    h = hashlib.sha256()
    for n, p in model.named_parameters():
        if not (".down." in n or ".up." in n or "LayerNorm" in n or n.startswith("head.")):
            h.update(p.detach().numpy().tobytes())
    return h.hexdigest()[:12]

tok = AutoTokenizer.from_pretrained(BASE)
encoder = AutoModel.from_pretrained(BASE); add_adapters(encoder, 16)
model = Router(encoder, 6).eval()
heads = {"route": torch.nn.Linear(384, 6), "lookup": torch.nn.Linear(384, 3)}
names = {"route": ROUTES, "lookup": LOOKUPS}
msgs = ["Can I preorder Small Habits?", "How do I update my address?", "Any news on BK-1004?"]
print("base weights", base_hash(model))
for task in ["route", "lookup", "route"]:
    t0 = time.perf_counter()
    sd = load_file(f"ckpt/adapter_{task}.safetensors")
    model.head = heads[task]
    missing, unexpected = model.load_state_dict(sd, strict=False)
    ms = (time.perf_counter() - t0) * 1000
    with torch.no_grad():
        b = tok(msgs, padding=True, return_tensors="pt")
        pred = [names[task][i] for i in model(b).argmax(-1)]
    print(f"{task:6}: {', '.join(pred)}  ({ms:.0f} ms)")
print("base weights", base_hash(model))
