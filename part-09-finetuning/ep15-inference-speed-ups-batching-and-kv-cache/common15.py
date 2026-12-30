import os, time, statistics, torch
os.environ["HF_HUB_OFFLINE"] = "1"
from transformers import AutoModelForCausalLM, AutoTokenizer
SH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "shared/")
HELP = open(SH + "help/returns-books.md").read().split("---")[-1].strip()
Q = "I bought a novel 3 weeks ago and haven't read it. Can I send it back?"
def sync(dev):
    if dev == "mps": torch.mps.synchronize()
def timed(dev, f):
    sync(dev); t = time.perf_counter(); r = f(); sync(dev); return time.perf_counter() - t, r
def med(xs): return statistics.median(xs)
def load(name, dev, dt):
    tok = AutoTokenizer.from_pretrained(name)
    model = AutoModelForCausalLM.from_pretrained(name, dtype=dt).to(dev).eval()
    return tok, model
def msgs(q, page=True):
    m = [{"role": "system", "content": "You are Bookshop Helper. Answer only from this page:\n" + HELP}] if page else []
    return m + [{"role": "user", "content": q}]
