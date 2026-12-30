"""One batch of 4 (question, page) pairs: the similarity grid MultipleNegativesRankingLoss scores."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import torch, torch.nn.functional as F
from sentence_transformers import SentenceTransformer
from sentence_transformers.sentence_transformer.losses import MultipleNegativesRankingLoss
from common17 import BASE, load_pages
pages = load_pages()
batch = [("Do vouchers expire?", "gift-cards"), ("Is P&P included?", "delivery-cost"),
         ("Points value?", "loyalty"), ("Halt my order please", "cancel")]
m = SentenceTransformer(BASE, device="cpu"); m.eval()
q = m.encode([x for x, _ in batch], convert_to_tensor=True, normalize_embeddings=True)
p = m.encode([pages[y] for _, y in batch], convert_to_tensor=True, normalize_embeddings=True)
cos = q @ p.T
print("cosine, rows = questions, columns = pages", [y for _, y in batch])
for (x, _), row in zip(batch, cos): print(f"{x:22s}", " ".join(f"{v:5.2f}" for v in row.tolist()))
logits = 20 * cos                     # scale = 20 (the loss's default)
labels = torch.arange(4)              # right page = same row number (the diagonal)
per_row = F.cross_entropy(logits, labels, reduction="none")
print("softmax prob of the right page", [round(v, 3) for v in logits.softmax(1).diag().tolist()])
print("per-question loss", [round(v, 3) for v in per_row.tolist()], "mean", round(per_row.mean().item(), 3))
# the library's loss on the same batch (no dropout: eval mode)
loss = MultipleNegativesRankingLoss(m)
feats = [m.preprocess([x for x, _ in batch]), m.preprocess([pages[y] for _, y in batch])]
with torch.no_grad(): print("MultipleNegativesRankingLoss", round(loss(feats, None).item(), 3))
