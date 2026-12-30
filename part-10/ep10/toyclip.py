"""Toy CLIP, not a real model: a tiny CNN image encoder and a frozen all-MiniLM-L6-v2 text encoder
with a small trainable projection, trained with CLIP's symmetric contrastive loss (Radford et al. 2021, Figure 3)."""
import os, math
os.environ["HF_HUB_OFFLINE"] = "1"
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F

D = 64  # size of the shared embedding


def to_tensor(images):
    a = np.stack([np.asarray(im, dtype=np.float32) / 255 for im in images])
    return torch.from_numpy(a).permute(0, 3, 1, 2)


_st = None
def minilm(texts):
    """Frozen text encoder: all-MiniLM-L6-v2 from the local cache, 384 numbers per text."""
    global _st
    if _st is None:
        from sentence_transformers import SentenceTransformer
        _st = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", device="cpu")
    return torch.from_numpy(_st.encode(list(texts), normalize_embeddings=True))


class ImageEncoder(nn.Module):
    def __init__(self):
        super().__init__()
        self.conv = nn.Sequential(
            nn.Conv2d(3, 16, 3, stride=2, padding=1), nn.ReLU(),
            nn.Conv2d(16, 32, 3, stride=2, padding=1), nn.ReLU(),
            nn.Conv2d(32, 64, 3, stride=2, padding=1), nn.ReLU(),
            nn.Conv2d(64, 64, 3, stride=2, padding=1), nn.ReLU())
        self.proj = nn.Linear(64 * 6 * 6, D)  # W_i

    def forward(self, x):
        return self.proj(self.conv(x).flatten(1))


class ToyCLIP(nn.Module):
    def __init__(self):
        super().__init__()
        self.image = ImageEncoder()
        self.text = nn.Linear(384, D)  # W_t, on top of frozen MiniLM
        self.t = nn.Parameter(torch.tensor(math.log(1 / 0.07)))  # learned temperature

    def embed_images(self, x):
        return F.normalize(self.image(x), dim=1)

    def embed_texts(self, m):
        return F.normalize(self.text(m), dim=1)


def clip_loss(model, x, m):
    I = model.embed_images(x)   # 32 x 64
    T = model.embed_texts(m)    # 32 x 64
    scale = model.t.exp().clamp(max=100)
    logits = I @ T.T * scale    # 32 x 32
    labels = torch.arange(len(x))
    loss_i = F.cross_entropy(logits, labels)
    loss_t = F.cross_entropy(logits.T, labels)
    return (loss_i + loss_t) / 2
