"""Where accuracy drops: round every Linear weight to N bits (absmax, per tensor vs per row), then score.
Also: activation outliers in the router (inputs to Linear layers) and a toy absmax example."""
import os, sys, json, pathlib, copy
os.environ["HF_HUB_OFFLINE"] = "1"
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import torch
from data import texts, y, te, LABELS
from transformers import AutoModelForSequenceClassification, AutoTokenizer
HERE = pathlib.Path(__file__).parent; SRC = HERE / "router_fp32"
hard = [json.loads(l) for l in (pathlib.Path(__file__).resolve().parents[1] / "shared/hard_test_ep10.jsonl").open()]
T = [texts[i] for i in te]; TY = [y[i] for i in te]
H = [h["text"] for h in hard]; HY = [LABELS.index(h["label"]) for h in hard]
tok = AutoTokenizer.from_pretrained(SRC)
base = AutoModelForSequenceClassification.from_pretrained(SRC).eval()

def fake(w, bits, per_row):
    qmax = 2 ** (bits - 1) - 1
    amax = w.abs().amax(dim=1, keepdim=True) if per_row else w.abs().max()
    s = amax / qmax
    return (w / s).round().clamp(-qmax, qmax) * s

@torch.no_grad()
def preds(m, xs): return m(**tok(xs, padding=True, return_tensors="pt")).logits.argmax(1).tolist()
ref = preds(base, T) + preds(base, H)

print("toy absmax int8:")
v = torch.tensor([0.02, -0.05, 0.11, 0.03, 8.0])
s = v.abs().max() / 127; q = (v / s).round()
print(" x    ", v.tolist()); print(" codes", q.int().tolist()); print(" back ", [round(a, 3) for a in (q * s).tolist()])
v2 = v[:4]; s2 = v2.abs().max() / 127; q2 = (v2 / s2).round()
print(" without 8.0: codes", q2.int().tolist(), "back", [round(a, 3) for a in (q2 * s2).tolist()])

print("bits  scale     test   hard   changed(of 89)")
rows = []
for bits in [8, 6, 4, 3, 2]:
    for per_row in [False, True]:
        m = copy.deepcopy(base)
        for mod in m.modules():
            if isinstance(mod, torch.nn.Linear): mod.weight.data = fake(mod.weight.data, bits, per_row)
        pt, ph = preds(m, T), preds(m, H)
        r = dict(bits=bits, scale="row" if per_row else "tensor", test=sum(a == b for a, b in zip(pt, TY)),
                 hard=sum(a == b for a, b in zip(ph, HY)), changed=sum(a != b for a, b in zip(pt + ph, ref)))
        rows.append(r); print(f"{bits}     {r['scale']:<8}  {r['test']}/47  {r['hard']}/42  {r['changed']}")
json.dump(rows, open(HERE / "sweep.json", "w"))

# weight error: one real matrix, per tensor vs per row, 4 bits
W = base.bert.encoder.layer[0].intermediate.dense.weight.data
for per_row in [False, True]:
    e = ((W - fake(W, 4, per_row)).abs().mean() / W.abs().mean()).item()
    print("4-bit error layer0 intermediate", "row" if per_row else "tensor", round(e, 3))
print("W absmax", round(W.abs().max().item(), 3), "median |w|", round(W.abs().median().item(), 4))
print("share of |w| rounded to 0 at 4 bits per tensor", round((fake(W, 4, False) == 0).float().mean().item(), 3),
      "per row", round((fake(W, 4, True) == 0).float().mean().item(), 3))

# activation outliers: max |x| per hidden dim at inputs of every Linear, over the 89 messages
acts = {}
def hook(name):
    def f(mod, inp, out):
        a = inp[0].detach().abs().reshape(-1, inp[0].shape[-1]).amax(0)
        acts[name] = torch.maximum(acts[name], a) if name in acts else a
    return f
hs = [mod.register_forward_hook(hook(n)) for n, mod in base.named_modules() if isinstance(mod, torch.nn.Linear)]
with torch.no_grad():
    for x in T + H: base(**tok([x], return_tensors="pt"))
for h in hs: h.remove()
print("layer-input  dims>6.0  max|x|  median dim max")
over = 0; tot = 0
for n, a in acts.items():
    k = int((a > 6.0).sum()); over += k; tot += a.numel()
    if "layer.0." in n or "layer.5." in n or "classifier" in n or k:
        print(f"{n:<45} {k:>3} {a.max().item():7.2f} {a.median().item():7.2f}  top dims {a.topk(3).indices.tolist()}")
print("total dims > 6.0:", over, "of", tot)
json.dump({n: dict(over=int((a > 6.0).sum()), mx=round(a.max().item(), 2), med=round(a.median().item(), 2), top=a.topk(3).indices.tolist()) for n, a in acts.items()}, open(HERE / "acts.json", "w"), indent=1)
zs = {}
for pr in [False, True]: zs["row" if pr else "tensor"] = round((fake(W, 4, pr) == 0).float().mean().item(), 3)
json.dump(dict(zero=zs, amax=round(W.abs().max().item(), 3), med=round(W.abs().median().item(), 4)), open(HERE / "wstats.json", "w"))
