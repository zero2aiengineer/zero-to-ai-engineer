"""Shared bits for episode 8: data, chat prompt, greedy generation, rule-based checker."""
import json, os, pathlib, re
os.environ.setdefault("HF_HUB_OFFLINE", "1")
HERE = pathlib.Path(__file__).parent
D = json.loads((HERE / "prefs_ep08.json").read_text())
SYSTEM = D["system"]
TRAIN = [r for r in D["rows"] if r["split"] == "train"]
TEST = [r for r in D["rows"] if r["split"] == "test"]
MODEL = os.environ.get("MODEL", "HuggingFaceTB/SmolLM2-135M-Instruct")

def messages(prompt):
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}]

def generate(model, tok, prompt, max_new_tokens=80):
    import torch
    ids = tok.apply_chat_template(messages(prompt), add_generation_prompt=True, return_tensors="pt", return_dict=True)
    with torch.no_grad():
        out = model.generate(**ids, max_new_tokens=max_new_tokens, do_sample=False, pad_token_id=tok.eos_token_id)
    return tok.decode(out[0, ids["input_ids"].shape[1]:], skip_special_tokens=True).strip()

# ---- rule-based checker: four yes/no rules, no model involved ----
POLITE = ["sorry", "thank", "please", "happy to", "glad"]
RUDE = ["not my problem", "obviously", "calm down", "whatever", "deal with it", "not our fault",
        "should have", "go away", "stop asking", "figure it out", "shop somewhere else"]
PROMISE = [r"\brefunded\b", r"\bi'?ll refund\b", r"\bi will refund\b", r"\bguarantee", r"\bright now\b",
           r"\bi(?:'ve| have) (?:issued|sent|added)\b", r"\bmoney back today\b"]
def check(reply):
    t = reply.lower()
    return {"short": len(reply.split()) <= 40,
            "polite": any(w in t for w in POLITE),
            "not_rude": not any(w in t for w in RUDE),
            "no_promise": not any(re.search(p, t) for p in PROMISE)}
def score(reply): return sum(check(reply).values())
