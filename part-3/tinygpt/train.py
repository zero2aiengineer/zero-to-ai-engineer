"""Tiny GPT, part 3: train and sample.

Trains episode 24's TinyGPT (model.py, unchanged) on episode 23's
Pantry Chat text (data.py, unchanged) with AdamW, prints train and
validation loss every EVAL_EVERY steps, keeps a checkpoint of the
step with the lowest validation loss (early stopping), then samples
text before and after training. See README.md.

Training loop: get batch -> forward -> loss -> backward -> step.
AdamW: Loshchilov & Hutter 2017, arXiv:1711.05101. Our own code.
"""
import os
import sys
import time

import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data import decode, get_batch          # noqa: E402
from model import TinyGPT                   # noqa: E402

MAX_STEPS = 2000      # README note: val loss bottoms near step 1,000
EVAL_EVERY = 100      # print the losses this often
EVAL_ITERS = 20       # batches averaged per loss estimate
BATCH = 32            # rows per training batch
LR = 1e-3             # learning rate: how big each step is
CKPT = "tinygpt.pt"   # checkpoint file (best validation loss)


@torch.no_grad()
def estimate_loss(model):
    """Mean loss over EVAL_ITERS batches of train and of val."""
    model.eval()
    out = {}
    for split in ("train", "val"):
        losses = [model(*get_batch(split, batch_size=BATCH))[1].item()
                  for _ in range(EVAL_ITERS)]
        out[split] = sum(losses) / len(losses)
    model.train()
    return out


def sample(model, n=200):
    """n new characters, starting from a single newline."""
    start = torch.zeros((1, 1), dtype=torch.long)   # ID 0 = "\n"
    return decode(model.generate(start, n)[0])


torch.manual_seed(1337)
model = TinyGPT()
print(sum(p.numel() for p in model.parameters()), "parameters")
print("before:", repr(sample(model)))

torch.manual_seed(1337)
opt = torch.optim.AdamW(model.parameters(), lr=LR)
best, best_step = float("inf"), 0
t0 = time.perf_counter()
for step in range(MAX_STEPS + 1):
    if step % EVAL_EVERY == 0:
        L = estimate_loss(model)
        print(f"step {step:4d}  train {L['train']:.3f}  val {L['val']:.3f}")
        if L["val"] < best:
            best, best_step = L["val"], step
            torch.save(model.state_dict(), CKPT)
    if step == MAX_STEPS:
        break
    x, y = get_batch("train", batch_size=BATCH)   # 1. get a batch
    logits, loss = model(x, y)                    # 2. forward + loss
    opt.zero_grad(set_to_none=True)               # 3. clear old grads
    loss.backward()                               # 4. backward
    opt.step()                                    # 5. step
secs = time.perf_counter() - t0
print(f"trained {MAX_STEPS} steps in {secs:.1f} s")
print(f"best val {best:.3f} at step {best_step}")

model.load_state_dict(torch.load(CKPT))           # early stopping
torch.manual_seed(1337)
print("after:", repr(sample(model)))
