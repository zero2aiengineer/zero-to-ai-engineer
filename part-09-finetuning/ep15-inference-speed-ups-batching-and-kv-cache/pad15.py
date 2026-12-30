"""Right vs left padding for a decoder-only model: same two prompts, greedy, 24 new tokens."""
import os, sys, json, torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common15 import *
name = os.environ["MODEL"]; dev = os.environ.get("DEV", "mps")
tok, model = load(name, dev, torch.float32)
qs = ["Where is my order?", "I ordered two novels last Tuesday and the tracking page has not changed since. Can you check?"]
texts = [tok.apply_chat_template(msgs(q, page=False), add_generation_prompt=True, tokenize=False) for q in qs]
def run(side, batch):
    tok.padding_side = side
    e = tok(batch, return_tensors="pt", padding=True, add_special_tokens=False).to(dev)
    out = model.generate(**e, do_sample=False, max_new_tokens=24)
    return [tok.decode(o[e["input_ids"].shape[1]:], skip_special_tokens=True) for o in out]
alone = run("left", texts[:1])[0]
print("alone :", repr(alone))
print("left  :", repr(run("left", texts)[0]))
print("right :", repr(run("right", texts)[0]))
# the film's >>> lines
def show(src, val): print(">>>", src); print(repr(val))
run2 = lambda side: run(side, texts)
show('run("left")[0][:40]', run2("left")[0][:40])
show('run("right")[0]', run2("right")[0])
show('run("left")[0] == alone', run2("left")[0] == alone)
show('run("right")[1][:40]', run2("right")[1][:40])
show('run("left")[1][:40]', run2("left")[1][:40])
