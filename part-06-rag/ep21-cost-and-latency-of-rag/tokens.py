"""Count tokens with a small open tokenizer (all-MiniLM-L6-v2).
Each model family has its own tokenizer, so real counts differ."""
from transformers import AutoTokenizer, logging

logging.set_verbosity_error()
tok = AutoTokenizer.from_pretrained("sentence-transformers/all-MiniLM-L6-v2")


def count(text):
    return len(tok.tokenize(text))
