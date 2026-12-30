"""Step 5: quantise the merged router's Linear layers to int8 (torchao), then check size, answers and routing."""
import os, sys, io, json, pathlib, warnings
os.environ["HF_HUB_OFFLINE"] = "1"; warnings.filterwarnings("ignore")
import torch
torch.set_num_threads(4)
from transformers import AutoModelForSequenceClassification, AutoTokenizer
from torchao.quantization import quantize_, Int8WeightOnlyConfig
HERE = pathlib.Path(__file__).parent; SRC = HERE / "router_fp32"
P = json.load(open(HERE / "probs.json")); TH = json.load(open(HERE / "threshold.json"))["threshold"]
tok = AutoTokenizer.from_pretrained(SRC)
def size_mb(m): b = io.BytesIO(); torch.save(m.state_dict(), b); return round(b.tell() / 1e6, 1)
@torch.no_grad()
def probs(m, xs): return [torch.softmax(m(**tok([x], return_tensors="pt")).logits, -1)[0] for x in xs]
X = P["test_text"] + P["hard_text"]; Y = P["test_y"] + P["hard_y"]
fp = AutoModelForSequenceClassification.from_pretrained(SRC).eval()
q = AutoModelForSequenceClassification.from_pretrained(SRC).eval(); quantize_(q, Int8WeightOnlyConfig())
pf, pq = probs(fp, X), probs(q, X)
R = {}
for nm, pp in [("fp32", pf), ("int8", pq)]:
    lab = [int(p.argmax()) for p in pp]; keep = [float(p.max()) >= TH for p in pp]
    R[nm] = [f"{sum(a == b for a, b in zip(lab[:47], Y[:47]))}/47", f"{sum(a == b for a, b in zip(lab[47:], Y[47:]))}/42",
             f"{sum(not k for k in keep)}/89"]
print(f"size MB     fp32 {size_mb(fp)}   int8 {size_mb(q)}")
for i, row in enumerate(["test", "hard", "to human"]):
    print(f"{row:<11} {R['fp32'][i]:<10} {R['int8'][i]}")
print(f"labels changed {sum(int(a.argmax()) != int(b.argmax()) for a, b in zip(pf, pq))}/89  "
      f"routes changed {sum((float(a.max()) >= TH) != (float(b.max()) >= TH) for a, b in zip(pf, pq))}/89")
for x, a, b in zip(X, pf, pq):
    if (float(a.max()) >= TH) != (float(b.max()) >= TH):
        print(f"{x!r} {float(a.max()):.3f} -> {float(b.max()):.3f}")
