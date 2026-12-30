"""The >>> lines shown on screen (CPU, fp32)."""
import sys, os, torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common16 import *
tok, target, draft = load("cpu", torch.float32)
passes = {"n": 0}
target.register_forward_hook(lambda m, i, o: passes.__setitem__("n", passes["n"] + 1))
def show(expr, val): print(">>> " + expr); print(repr(val) if not isinstance(val, str) else val)
d_tok = AutoTokenizer.from_pretrained(DRAFT)
show("d_tok.get_vocab() == tok.get_vocab()", d_tok.get_vocab() == tok.get_vocab())
ids = encode(tok, "delivery", "cpu"); n = ids["input_ids"].shape[1]
passes["n"] = 0
plain = target.generate(**ids, max_new_tokens=64, do_sample=False); p_plain = passes["n"]
passes["n"] = 0
fast = target.generate(**ids, assistant_model=draft, max_new_tokens=64, do_sample=False); p_fast = passes["n"]
show("torch.equal(plain, fast)", torch.equal(plain, fast))
show("fast.shape[1] - n", fast.shape[1] - n)
show("p_plain, p_fast   # hook counts", (p_plain, p_fast))
new = fast[0, n:]
show("tok.decode(new, skip_special_tokens=True)", repr(tok.decode(new, skip_special_tokens=True)))
