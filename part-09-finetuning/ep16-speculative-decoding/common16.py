"""Shared bits for Fine-tuning #16: load target (360M) and draft (135M), the Bookshop Helper prompts."""
import os, time, torch
os.environ["HF_HUB_OFFLINE"] = "1"               # local cache only; never download
from transformers import AutoModelForCausalLM, AutoTokenizer
TARGET = os.environ["TARGET"]   # a cached open model (the 360M instruct model here)
DRAFT = os.environ["DRAFT"]     # a smaller cached model with the same tokenizer (135M)
HELPDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "shared/help/")
def page(name): return open(HELPDIR + name + ".md").read().split("---")[-1].strip()
SYS = "You are Bookshop Helper. Answer only from this page:\n"
PROMPTS = {
  "returns":  (SYS + page("returns-books"), "I bought a novel 3 weeks ago and haven't read it. Can I send it back?"),
  "delivery": (SYS + page("delivery-uk"), "How long does standard UK delivery take?"),
  "damaged":  (SYS + page("damaged"), "My book arrived with a torn cover. What should I do?"),
  "repeat":   ("You are Bookshop Helper.", "Repeat this sentence exactly: Your order BK-1012 was dispatched on Monday and should arrive in 3-5 working days."),
  "poem":     ("You are Bookshop Helper.", "Write a four-line poem about a cat who lives in a bookshop."),
  "gift":     ("You are Bookshop Helper.", "Suggest three ideas for a gift for someone who loves crime novels."),
}
def sync(dev):
    if dev == "mps": torch.mps.synchronize()
def load(dev="cpu", dtype=torch.float32):
    tok = AutoTokenizer.from_pretrained(TARGET)
    target = AutoModelForCausalLM.from_pretrained(TARGET, dtype=dtype).to(dev).eval()
    draft = AutoModelForCausalLM.from_pretrained(DRAFT, dtype=dtype).to(dev).eval()
    return tok, target, draft
def encode(tok, key, dev):
    sys_, q = PROMPTS[key]
    msgs = [{"role": "system", "content": sys_}, {"role": "user", "content": q}]
    return tok.apply_chat_template(msgs, add_generation_prompt=True, return_tensors="pt", return_dict=True).to(dev)
