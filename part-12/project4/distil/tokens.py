"""Token counts with a cached local tokenizer (SmolLM2-135M-Instruct, HF_HUB_OFFLINE=1).
Every provider has its own tokenizer, so these are ESTIMATES; use the provider's token counting for real figures."""
import os
os.environ.setdefault("HF_HUB_OFFLINE", "1")
from functools import lru_cache
from huggingface_hub import hf_hub_download
from tokenizers import Tokenizer

@lru_cache(1)
def tok():
    return Tokenizer.from_file(hf_hub_download("HuggingFaceTB/SmolLM2-135M-Instruct", "tokenizer.json"))
def count(text): return len(tok().encode(text, add_special_tokens=False).ids) if text else 0
