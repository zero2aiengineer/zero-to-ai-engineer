"""Replays every REPL line shown on screen, in order, through a real interactive console."""
import code, io, os, sys, contextlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ["HF_HUB_OFFLINE"] = "1"
SETUP = r'''
import torch, logging
torch.manual_seed(9)
from torch.autograd.graph import saved_tensors_hooks
from transformers import AutoModel, AutoTokenizer, BitsAndBytesConfig
from transformers.utils import logging as tl; tl.set_verbosity_error(); tl.disable_progress_bar()
MINI = "sentence-transformers/all-MiniLM-L6-v2"
model = AutoModel.from_pretrained(MINI)
tok = AutoTokenizer.from_pretrained(MINI)
params = list(model.parameters())
def mb(ts):  # total size in megabytes
    s = sum(t.nbytes for t in ts)
    return round(s / 1e6, 1)
q = ["Where is my order BK-1003?"] * 16
batch = tok(q, padding="max_length",
            max_length=32, return_tensors="pt")
'''
SCENES = {
 "weights": [">>> sum(p.numel() for p in params)", ">>> mb(params)",
             ">>> mb(p.half() for p in params)", ">>> mb(p.bfloat16() for p in params)"],
 "grads#setup": ["out = model(**batch).last_hidden_state", "loss = out.mean(1).pow(2).mean()", "loss.backward()"],
 "grads": [">>> gs = [p.grad for p in params]", ">>> gs = [g for g in gs if g is not None]",
           ">>> len(params), len(gs)", ">>> mb(gs)"],
 "adam#setup": ["opt = torch.optim.AdamW(params, lr=2e-5)", "opt.step()"],
 "adam": [">>> sorted(opt.state[params[0]])", ">>> st = list(opt.state.values())",
          '>>> mb(s["exp_avg"] for s in st)', '>>> mb(s["exp_avg_sq"] for s in st)'],
 "acts#setup": ['''
def batch_of(bs):                               # bs messages, 32 tokens each
    return tok(["Where is my order BK-1003?"] * bs, padding="max_length", max_length=32, return_tensors="pt")
def act_mb(bs):
    saved = []
    def keep(t):
        saved.append(t); return t
    # count what autograd saves for backward
    with saved_tensors_hooks(keep, lambda t: t):
        out = model(**batch_of(bs))
    # weights left out: they are not activations
    w = {p.data_ptr() for p in params}          # weights are not activations
    uniq = {t.data_ptr(): t for t in saved if t.data_ptr() not in w}
    return mb(uniq.values())
'''],
 "acts": [">>> act_mb(16)", ">>> act_mb(32)", ">>> act_mb(64)"],
 "wall": [">>> n = 7e9   # made-up 7B-parameter model", ">>> n * 4 / 1e9   # GB of fp32 weights"],
 "scale": [">>> n = 7e9   # made-up 7B-parameter model", ">>> n * (4 + 4 + 8) / 1e9   # full, fp32",
           ">>> n * 2 / 1e9   # frozen 16-bit base", ">>> n * 0.5 / 1e9   # frozen 4-bit base",
           ">>> n * 0.5 / 8 / 1e9   # + fp32 scale per 64"],
 "quant#setup": ["from q4 import *", "W = model.encoder.layer[0].intermediate.dense.weight.detach()"],
 "quant": [">>> W.nbytes   # real MiniLM weight, fp32", ">>> p, s = quantise(W, ABSMAX)  # 15 even steps",
           ">>> size(p, s)", ">>> round(W.nbytes / size(p, s), 2)"],
 "nf4#setup": ["import bitsandbytes.functional as BF", 'bnb_nf4 = BF.get_4bit_type("nf4", device="cpu").sort().values'],
 "nf4": [">>> NF4 = nf4_style_levels()", ">>> [round(v, 2) for v in NF4.tolist()[:8]]",
         ">>> err(W, dequantise(p, s, ABSMAX))",
         ">>> p, s = quantise(W, NF4)", ">>> err(W, dequantise(p, s, NF4))",
         ">>> (bnb_nf4 - NF4).abs().max().item()"],
 "lora#setup": ["import time", "import qlora_toy", "from qlora_toy import run"],
 "lora": [">>> run(quant=False)   # fp32 base + LoRA", ">>> run(quant=True)    # 4-bit base + LoRA"],
 "real#setup": ['''
cfg = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_use_double_quant=True,
    bnb_4bit_compute_dtype=torch.bfloat16)
m = AutoModel.from_pretrained(MINI,
    quantization_config=cfg, device_map="cpu")
'''],
 "real": [">>> q = m.encoder.layer[0].attention.self.query", ">>> type(q).__name__",
          ">>> round(m.get_memory_footprint() / 1e6, 1)"],
}
con = code.InteractiveConsole({"__name__": "__console__"})
def silent(src):
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        exec(compile(src, "<setup>", "exec"), con.locals)
silent(SETUP)
for key, lines in SCENES.items():
    if key.endswith("#setup"):
        for src in lines: silent(src)
        if key == "lora#setup": silent("qlora_toy.VERBOSE = False")
        continue
    print(f"== {key}")
    for line in lines:
        print(line)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            con.push(line[4:])
        sys.stdout.write(buf.getvalue())
        if key == "lora": print("  (secs", con.locals["qlora_toy"].LAST, ")")
