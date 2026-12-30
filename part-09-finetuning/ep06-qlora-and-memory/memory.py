"""Where training memory goes: real byte counts on the cached all-MiniLM-L6-v2 (CPU)."""
import os, torch
os.environ["HF_HUB_OFFLINE"] = "1"
from transformers import AutoModel, AutoTokenizer
torch.manual_seed(9)
MINI = "sentence-transformers/all-MiniLM-L6-v2"
MB = 1e6

def nbytes(ts):
    return sum(t.numel() * t.element_size() for t in ts)

model = AutoModel.from_pretrained(MINI)          # fp32
tok = AutoTokenizer.from_pretrained(MINI)
params = list(model.parameters())
n = sum(p.numel() for p in params)
print("params", n)
print("fp32 weights MB", round(nbytes(params) / MB, 1))
for dt in (torch.float16, torch.bfloat16):
    print(dt, "weights MB", round(nbytes([p.to(dt) for p in params]) / MB, 1))

wptr = {p.data_ptr() for p in params}   # weights are not activations
texts = ["Where is my order BK-1003?"] * 16
batch = tok(texts, padding="max_length", max_length=32, return_tensors="pt")

# activations: tensors autograd keeps for the backward pass
saved = []
def pack(t):
    saved.append(t); return t
with torch.autograd.graph.saved_tensors_hooks(pack, lambda t: t):
    out = model(**batch).last_hidden_state
loss = out.mean(1).pow(2).mean()
uniq = {t.data_ptr(): t for t in saved if t.data_ptr() not in wptr}.values()
print("saved for backward MB (batch 16 x 32 tokens)", round(nbytes(uniq) / MB, 1))

loss.backward()
grads = [p.grad for p in params if p.grad is not None]
print("grads", len(grads), "MB", round(nbytes(grads) / MB, 1))

opt = torch.optim.AdamW(params, lr=2e-5)
opt.step()
st = opt.state[params[0]]
print("adam state keys", sorted(st.keys()))
moments = [s[k] for s in opt.state.values() for k in ("exp_avg", "exp_avg_sq")]
print("adam moments MB", round(nbytes(moments) / MB, 1))

for bs in (16, 32, 64):
    saved.clear()
    b = tok(["Where is my order BK-1003?"] * bs, padding="max_length", max_length=32, return_tensors="pt")
    with torch.autograd.graph.saved_tensors_hooks(pack, lambda t: t):
        model(**b).last_hidden_state.mean().backward()
    uniq = {t.data_ptr(): t for t in saved if t.data_ptr() not in wptr}.values()
    print("activations batch", bs, "MB", round(nbytes(uniq) / MB, 1))
