"""Tiny GPT, part 1: data and tokens.

Loads pantry.txt, builds a character-level tokeniser, splits the
data 90/10 into train and validation, and serves (x, y) batches.
Reused unchanged by parts 2 and 3. See README.md.
"""
from pathlib import Path

import torch

SEED = 1337          # fixed seed so every run gives the same batches
BLOCK_SIZE = 16      # context length: characters the model sees at once
BATCH_SIZE = 4       # rows (independent chunks) per batch
TRAIN_FRAC = 0.9     # first 90% train, last 10% validation

torch.manual_seed(SEED)

# 1. the dataset: one plain text file
text = (Path(__file__).parent / "pantry.txt").read_text(encoding="utf-8")

# 2. the vocabulary: every distinct character, sorted
chars = sorted(set(text))
vocab_size = len(chars)

# 3. the tokeniser: character <-> integer ID
stoi = {ch: i for i, ch in enumerate(chars)}
itos = {i: ch for i, ch in enumerate(chars)}


def encode(s):
    """Text -> list of token IDs."""
    return [stoi[c] for c in s]


def decode(ids):
    """List (or tensor) of token IDs -> text."""
    return "".join(itos[int(i)] for i in ids)


# 4. the whole text as one long tensor of IDs, split 90/10
data = torch.tensor(encode(text), dtype=torch.long)
n = int(TRAIN_FRAC * len(data))
train_data = data[:n]
val_data = data[n:]


def get_batch(split, block_size=BLOCK_SIZE, batch_size=BATCH_SIZE):
    """Random chunks from 'train' or 'val'.

    x: (batch_size, block_size) token IDs.
    y: the same chunks shifted one character left, so y[b, t] is
       the character that comes after x[b, t].
    """
    d = train_data if split == "train" else val_data
    ix = torch.randint(len(d) - block_size, (batch_size,))
    x = torch.stack([d[i:i + block_size] for i in ix])
    y = torch.stack([d[i + 1:i + block_size + 1] for i in ix])
    return x, y


if __name__ == "__main__":
    print(len(text), vocab_size)
    print(repr("".join(chars)))
    print(encode("eggs"), decode(encode("eggs")))
    print(len(train_data), len(val_data))
    x, y = get_batch("train")
    print(x.shape, y.shape)
