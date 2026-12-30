"""Replay the >>> lines shown in episode 17 and print what a Python REPL would echo."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import torch, torch.nn.functional as F
from sentence_transformers import SentenceTransformer
from common17 import BASE, load_pages
pages_d = load_pages(); ids = list(pages_d); pages = [pages_d[i] for i in ids]
def show(src, env):
    print(">>> " + src)
    try: v = eval(src, env)
    except SyntaxError: exec(src, env); return
    if v is not None: print(repr(v))
env = dict(torch=torch, F=F, ids=ids, pages=pages)
m = SentenceTransformer(BASE, device="cpu"); env["m"] = m
question = "Need it by tomorrow for a birthday"; env["question"] = question
env["P"] = m.encode(pages, normalize_embeddings=True)
env["q"] = m.encode(question, normalize_embeddings=True)
print("# embed scene")
for s in ["P.shape, q.shape", "top = (P @ q).argsort()[::-1]", "[ids[i] for i in top[:3]]",
          "[ids[i] for i in top].index('delivery-express') + 1"]: show(s, env)
print("# grid scene")
batch = [("Do vouchers expire?", "gift-cards"), ("Is P&P included?", "delivery-cost"),
         ("Points value?", "loyalty"), ("Halt my order please", "cancel")]
Q = m.encode([x for x, _ in batch], convert_to_tensor=True, normalize_embeddings=True)
Pb = m.encode([pages_d[y] for _, y in batch], convert_to_tensor=True, normalize_embeddings=True)
env["cos"] = Q @ Pb.T
for s in ["F.cross_entropy(20 * cos, torch.arange(4))", "(20 * cos).softmax(1).diag().round(decimals=2)"]: show(s, env)
