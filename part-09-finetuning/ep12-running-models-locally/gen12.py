"""Helpers the film's REPL uses: load the cached model, encode a chat, ask it a question."""
import os, time, torch
os.environ["HF_HUB_OFFLINE"] = "1"          # use the local cache only; never download
from transformers import AutoModelForCausalLM, AutoTokenizer, set_seed
MODEL = os.environ["MODEL"]                 # a cached open model, e.g. the 360M instruct model
tok = AutoTokenizer.from_pretrained(MODEL)
model = AutoModelForCausalLM.from_pretrained(MODEL)

def encode(q, system=None):
    msgs = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": q}]
    return tok.apply_chat_template(msgs, add_generation_prompt=True, return_tensors="pt", return_dict=True).to(model.device)

def ask(q, system=None, **kw):
    ids = encode(q, system)
    out = model.generate(**ids, max_new_tokens=60, **kw)
    new = out[0, ids["input_ids"].shape[1]:]          # reply tokens only
    return tok.decode(new, skip_special_tokens=True)
