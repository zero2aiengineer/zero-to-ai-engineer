"""Which of the 16 batched replies ran to the 128-token cap? (batch of 16, left padding, greedy)"""
import os, sys, json, torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from common15 import *
tok, model = load(os.environ["MODEL"], "mps", torch.float32); tok.padding_side = "left"
qs = json.load(open("batch_prompts.json"))
texts = [tok.apply_chat_template(msgs(q, page=False), add_generation_prompt=True, tokenize=False) for q in qs]
e = tok(texts, return_tensors="pt", padding=True, add_special_tokens=False).to("mps")
out = model.generate(**e, do_sample=False, max_new_tokens=128)[:, e["input_ids"].shape[1]:]
for q, row in zip(qs, out):
    ids = row.tolist(); n = ids.index(tok.eos_token_id) + 1 if tok.eos_token_id in ids else len(ids)
    print(n, repr(q), repr(tok.decode(ids[:n], skip_special_tokens=True)[:70]))
print(tok.apply_chat_template(msgs(qs[0], page=False), add_generation_prompt=True, tokenize=False))
