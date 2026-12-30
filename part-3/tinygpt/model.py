"""Tiny GPT, part 2: the model (causal self-attention).

A small GPT-style model: token + position embeddings, N blocks of
(multi-head causal self-attention + feed-forward, each with LayerNorm
and a residual connection), a final LayerNorm and a Linear layer to
vocabulary scores (logits). Written in episode 24, trained unchanged
in episode 25. Uses data.py (episode 23) for the vocabulary size and
block size. See README.md.

Attention formula from Vaswani et al. 2017, "Attention Is All You
Need": softmax(Q K^T / sqrt(d_k)) V, with -inf on future positions.
General method after Karpathy's nanoGPT; our own code.
"""
import torch
import torch.nn as nn
from torch.nn import functional as F

from data import BLOCK_SIZE, vocab_size

N_EMBD = 32                  # numbers per token vector (C)
N_HEAD = 4                   # attention heads per block
HEAD_SIZE = N_EMBD // N_HEAD  # 8: numbers per query, key and value
N_LAYER = 2                  # blocks stacked
FF_MULT = 4                  # feed-forward hidden size = 4 * N_EMBD


class Head(nn.Module):
    """One head of causal self-attention."""

    def __init__(self, head_size=HEAD_SIZE, n_embd=N_EMBD,
                 block_size=BLOCK_SIZE):
        super().__init__()
        self.head_size = head_size
        self.key = nn.Linear(n_embd, head_size, bias=False)
        self.query = nn.Linear(n_embd, head_size, bias=False)
        self.value = nn.Linear(n_embd, head_size, bias=False)
        # lower-triangular mask: 1 = may look, 0 = the future
        self.register_buffer(
            "tril", torch.tril(torch.ones(block_size, block_size)))

    def weights(self, x):
        """Attention weights, shape (B, T, T); each row sums to 1."""
        T = x.shape[1]
        q = self.query(x)                      # (B, T, head_size)
        k = self.key(x)                        # (B, T, head_size)
        scores = q @ k.transpose(-2, -1) / self.head_size ** 0.5
        scores = scores.masked_fill(self.tril[:T, :T] == 0,
                                    float("-inf"))
        return F.softmax(scores, dim=-1)       # (B, T, T)

    def forward(self, x):
        wei = self.weights(x)
        return wei @ self.value(x)             # (B, T, head_size)


class MultiHead(nn.Module):
    """Several heads side by side, joined, then mixed by a Linear."""

    def __init__(self, n_head=N_HEAD, head_size=HEAD_SIZE,
                 n_embd=N_EMBD, block_size=BLOCK_SIZE):
        super().__init__()
        self.heads = nn.ModuleList(
            [Head(head_size, n_embd, block_size) for _ in range(n_head)])
        self.proj = nn.Linear(n_head * head_size, n_embd)

    def forward(self, x):
        out = torch.cat([h(x) for h in self.heads], dim=-1)
        return self.proj(out)                  # (B, T, n_embd)


class FeedForward(nn.Module):
    """Per-position MLP: Linear, ReLU, Linear."""

    def __init__(self, n_embd=N_EMBD):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(n_embd, FF_MULT * n_embd),
            nn.ReLU(),
            nn.Linear(FF_MULT * n_embd, n_embd),
        )

    def forward(self, x):
        return self.net(x)


class Block(nn.Module):
    """Attention then feed-forward, each with LayerNorm + residual."""

    def __init__(self, n_embd=N_EMBD, n_head=N_HEAD,
                 block_size=BLOCK_SIZE):
        super().__init__()
        self.ln1 = nn.LayerNorm(n_embd)
        self.sa = MultiHead(n_head, n_embd // n_head, n_embd, block_size)
        self.ln2 = nn.LayerNorm(n_embd)
        self.ff = FeedForward(n_embd)

    def forward(self, x):
        x = x + self.sa(self.ln1(x))   # characters look back
        x = x + self.ff(self.ln2(x))   # each position thinks alone
        return x


class TinyGPT(nn.Module):
    """Token + position embeddings -> blocks -> LayerNorm -> logits."""

    def __init__(self, vocab_size=vocab_size, n_embd=N_EMBD,
                 n_head=N_HEAD, n_layer=N_LAYER, block_size=BLOCK_SIZE):
        super().__init__()
        self.block_size = block_size
        self.tok_emb = nn.Embedding(vocab_size, n_embd)
        self.pos_emb = nn.Embedding(block_size, n_embd)
        self.blocks = nn.Sequential(
            *[Block(n_embd, n_head, block_size) for _ in range(n_layer)])
        self.ln_f = nn.LayerNorm(n_embd)
        self.lm_head = nn.Linear(n_embd, vocab_size)

    def forward(self, idx, targets=None):
        """idx: (B, T) token IDs, T <= block_size.

        Returns (logits, loss): logits (B, T, vocab_size); loss is the
        mean cross-entropy against targets (B, T), or None.
        """
        B, T = idx.shape
        tok = self.tok_emb(idx)                          # (B, T, C)
        pos = self.pos_emb(torch.arange(T, device=idx.device))  # (T, C)
        x = self.blocks(tok + pos)                       # (B, T, C)
        logits = self.lm_head(self.ln_f(x))              # (B, T, vocab)
        loss = None
        if targets is not None:
            loss = F.cross_entropy(logits.view(B * T, -1),
                                   targets.view(B * T))
        return logits, loss

    @torch.no_grad()
    def generate(self, idx, max_new_tokens):
        """Append max_new_tokens sampled IDs to idx (B, T); return it."""
        for _ in range(max_new_tokens):
            ctx = idx[:, -self.block_size:]      # last block_size IDs
            logits, _ = self(ctx)
            probs = F.softmax(logits[:, -1, :], dim=-1)   # (B, vocab)
            nxt = torch.multinomial(probs, num_samples=1)  # (B, 1)
            idx = torch.cat([idx, nxt], dim=1)
        return idx


if __name__ == "__main__":
    torch.manual_seed(1337)
    model = TinyGPT()
    print(sum(p.numel() for p in model.parameters()), "parameters")
