"""Greedy replies for the 12 held-out prompts. Usage: gen.py base|<adapter dir> out.json"""
import sys, pathlib, json, time; sys.path.insert(0, str(pathlib.Path(__file__).parent))
from common import *
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
torch.manual_seed(9)
tok = AutoTokenizer.from_pretrained(MODEL)
model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float32)
if sys.argv[1] != "base":
    from peft import PeftModel
    model = PeftModel.from_pretrained(model, sys.argv[1])
model.eval()
t0 = time.time(); out = []
for r in TEST:
    rep = generate(model, tok, r["prompt"])
    out.append({"prompt": r["prompt"], "reply": rep, "check": check(rep), "score": score(rep),
                "fact": r["fact"], "has_fact": r["fact"].lower() in rep.lower(), "words": len(rep.split())})
pathlib.Path(sys.argv[2]).write_text(json.dumps(out, indent=1, ensure_ascii=False))
print(f"{len(out)} replies in {time.time()-t0:.1f} s")
for o in out: print(o["score"], o["words"], o["has_fact"], "|", o["prompt"], "->", o["reply"][:160].replace("\n", " "))
