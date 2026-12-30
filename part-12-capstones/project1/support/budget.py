"""Token counts and a cost budget. Counts use a cached local tokenizer: an ESTIMATE,
because every provider has its own tokenizer. Prices are MADE UP (check the provider's pricing page)."""
import glob, os, pathlib, statistics
from tokenizers import Tokenizer
from .pages import PROJECT, public_pages
HUB = pathlib.Path(os.environ.get("HF_HUB_CACHE", pathlib.Path.home() / ".cache/huggingface/hub"))
NAMES = {"smollm2": "models--HuggingFaceTB--SmolLM2-135M-Instruct",
         "minilm": "models--sentence-transformers--all-MiniLM-L6-v2"}
PRICE_IN, PRICE_OUT = 1.80, 9.00     # made-up USD per million tokens
_tok = {}

def tokenizer(name):
    if name not in _tok:            # local file only: nothing is downloaded
        path = sorted(glob.glob(str(HUB / NAMES[name] / "snapshots/*/tokenizer.json")))[0]
        t = Tokenizer.from_file(path)
        t.no_truncation(); t.no_padding()   # MiniLM's file pads and cuts at 128
        _tok[name] = t
    return _tok[name]

def tokens(text, name="smollm2"):
    return len(tokenizer(name).encode(text, add_special_tokens=False).ids)

def page_tokens(name="smollm2"):
    n = [tokens(p["text"], name) for p in public_pages()]
    return {"pages": len(n), "total": sum(n), "mean": round(statistics.mean(n), 1), "max": max(n)}

def budget(questions, k=3, out_tokens=80, n=1000):
    """Input = system prompt + k longest public pages (worst case) + question. Output: an assumption."""
    system = tokens((PROJECT / "plan" / "system_prompt.txt").read_text())
    pages = sorted((tokens(p["text"]) for p in public_pages()), reverse=True)[:k]
    q = round(statistics.mean(tokens(x) for x in questions))
    inp = system + sum(pages) + q
    usd = n * (inp * PRICE_IN + out_tokens * PRICE_OUT) / 1e6
    return {"system": system, "pages": sum(pages), "question": q,
            "input": inp, "output": out_tokens, "usd_per_1000": round(usd, 4)}
