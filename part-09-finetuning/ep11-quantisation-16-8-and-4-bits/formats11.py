"""How numbers are stored: bits, range, one real router weight rounded each way."""
import os, sys, pathlib, torch
os.environ["HF_HUB_OFFLINE"] = "1"
from transformers import AutoModelForSequenceClassification
m = AutoModelForSequenceClassification.from_pretrained(pathlib.Path(__file__).parent / "router_fp32").eval()
W = m.bert.encoder.layer[0].attention.self.query.weight.detach()
row = W[0]; x = row[5].item(); amax = row.abs().max().item()   # layer 0 query, row 0, column 5
VALUE = sys.argv[1:] == ["--value"]
if VALUE:
    print(f"fp32  {x:.8f}   row absmax {amax:.4f}")
    print("fp16 ", repr(torch.tensor(x).half().item()))
    print("bf16 ", repr(torch.tensor(x).bfloat16().item()))
    for bits, qmax in [(8, 127), (4, 7)]:
        s = amax / qmax; q = round(x / s)
        print(f"int{bits}  code {q} x scale {s:.6f} = {q * s:.6f}")
    sys.exit()
for dt in [torch.float32, torch.float16, torch.bfloat16]:
    f = torch.finfo(dt); print(f"{str(dt).split('.')[1]:<9}{f.bits} bits  max {f.max:<12.6g} eps {f.eps:.3g}")
for dt in [torch.int8]:
    i = torch.iinfo(dt); print(f"int8     {i.bits:<2} bits  {i.min} to {i.max}")
print("int4     4  bits  -8 to 7 (16 levels)")
emb = m.bert.embeddings.word_embeddings.weight
lin = sum(mod.weight.numel() for mod in m.modules() if isinstance(mod, torch.nn.Linear))
tot = sum(p.numel() for p in m.parameters())
print("params", tot, "linear weights", lin, "word embeddings", emb.numel(), "MB fp32", round(emb.nbytes / 1e6, 1))
print("bytes per million weights: fp32 4.0 MB, fp16/bf16 2.0 MB, int8 1.0 MB, int4 0.5 MB")
