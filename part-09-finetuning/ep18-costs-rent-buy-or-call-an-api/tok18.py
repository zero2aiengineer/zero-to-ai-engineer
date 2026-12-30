"""Count the router prompt's tokens with a stand-in tokenizer (cached MiniLM's WordPiece).
A hosted model's tokenizer counts differently: use the provider's token counting for real figures."""
import os, sys, pathlib, statistics
os.environ["HF_HUB_OFFLINE"] = "1"
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from data import texts
from transformers import AutoTokenizer
tok = AutoTokenizer.from_pretrained("sentence-transformers/all-MiniLM-L6-v2")
SYSTEM = ("You route Bookshop Helper customer messages. Reply with exactly one label: "
          "orders, returns, delivery, stock, account or other. "
          "orders: order status or changes. returns: sending items back or refunds. "
          "delivery: shipping times, costs and countries. stock: whether a book is available. "
          "account: login, password, membership. other: anything else.")
n_sys = len(tok(SYSTEM, add_special_tokens=False)["input_ids"])
n_msg = [len(tok(t, add_special_tokens=False)["input_ids"]) for t in texts]
print(f"instructions {n_sys} tokens   message mean {statistics.mean(n_msg):.1f}  max {max(n_msg)}")
print(f"prompt mean {n_sys + statistics.mean(n_msg):.1f}  max {n_sys + max(n_msg)}   (stand-in tokenizer)")
