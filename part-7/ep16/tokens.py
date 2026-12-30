"""Estimate tokens with a small open tokenizer (all-MiniLM-L6-v2), run
locally. Each model family has its own tokenizer, so real counts differ:
every count from here is an estimate."""
import os
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")
from transformers import AutoTokenizer, logging

logging.set_verbosity_error()
tok = AutoTokenizer.from_pretrained("sentence-transformers/all-MiniLM-L6-v2")


def count(text):
    return len(tok.tokenize(text))
