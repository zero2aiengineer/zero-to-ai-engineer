# tinygpt: shared code for "Build a tiny GPT" (How LLMs Work #23–25)

`data.py` is written in episode 23 (part 1: data and tokens) and is reused **unchanged** by
episodes 24 (attention) and 25 (train and sample). Do not edit it; import from it.

Method follows the general approach popularised by Andrej Karpathy's "Let's build GPT: from scratch,
in code, spelled out" lecture and nanoGPT (https://github.com/karpathy/nanoGPT, MIT). The code and
the corpus are our own.

## Files
- `pantry.txt`: original corpus, 3,674 characters of Pantry Chat dialogue (`you:` / `bot:` lines,
  all lower case). Written for the series; no copied text.
- `data.py`: dataset, character tokeniser, 90/10 split, batches.

## Running
Python 3.12, PyTorch on CPU (episode 23 used torch 2.16.0, NumPy 2.5.5):

    uv run --no-project --with torch --with numpy python -I your_script.py

`-I` does not add the script's folder or `PYTHONPATH` to `sys.path`, so scripts elsewhere must add it:

    import sys
    sys.path.insert(0, ".")
    from data import vocab_size, encode, decode, get_batch, train_data, val_data

`data.py` finds `pantry.txt` next to itself, so the working directory does not matter.

## API

| Name | Type | Value / meaning |
|---|---|---|
| `SEED` | int | `1337`. `torch.manual_seed(SEED)` runs **on import**. |
| `BLOCK_SIZE` | int | `16`: context length (characters per row) |
| `BATCH_SIZE` | int | `4`: rows per batch |
| `TRAIN_FRAC` | float | `0.9` |
| `text` | str | the whole corpus, 3,674 characters |
| `chars` | list[str] | sorted distinct characters (the vocabulary): `'\n ,.:?abcdefghijklmnoprstuvwxy'` |
| `vocab_size` | int | `30` |
| `stoi` | dict[str, int] | character → ID (`stoi['e'] == 10`) |
| `itos` | dict[int, str] | ID → character |
| `encode(s)` | str → list[int] | `encode("eggs") == [10, 12, 12, 23]`; raises `KeyError` on a character not in the vocab (e.g. `q`, `z`, capitals, digits) |
| `decode(ids)` | list/tensor of int → str | accepts a Python list or a 1-D tensor |
| `data` | LongTensor, shape (3674,) | the whole text as IDs |
| `train_data` | LongTensor, shape (3306,) | first 90% (`data[:3306]`) |
| `val_data` | LongTensor, shape (368,) | last 10% |
| `get_batch(split, block_size=16, batch_size=4)` | → `(x, y)` | `split` is `"train"` or `"val"` (anything else = val). `x`, `y`: LongTensor `(batch_size, block_size)`; `y[b, t]` is the character after `x[b, t]` (y = x shifted left by one). Start positions come from `torch.randint` (global generator). |

## Reproducibility
Because the seed is set on import, the **first** call after a fresh import is fixed. In episode 23:

    torch.manual_seed(1337)
    x, y = get_batch("train", block_size=8, batch_size=4)
    # x[2] -> 'rice is ', y[2] -> 'ice is o'
    # x = [[29,20,25,4,1,6,9,9],[20,10,23,1,18,14,17,16],[22,14,8,10,1,14,23,1],[1,27,10,1,13,6,26,10]]

Any other `torch.randint`/`torch.randn` call before `get_batch` (e.g. creating model weights) moves the
generator, so later episodes should call `torch.manual_seed(SEED)` themselves at the point they want fixed
and report the outputs they actually get.

Each row of a batch holds `block_size` training examples (context of length 1..block_size → next
character), so one default batch is 4 × 16 = 64 next-character predictions.

---

# model.py (episode 24, part 2: attention)

`model.py` is written in episode 24 and is reused **unchanged** by episode 25 (train and sample).
It imports `BLOCK_SIZE` and `vocab_size` from `data.py`, so add the tinygpt folder to `sys.path` first
(as above), then:

    from model import TinyGPT, Head, MultiHead, FeedForward, Block
    from model import N_EMBD, N_HEAD, HEAD_SIZE, N_LAYER

Own code, PyTorch, CPU. Attention formula from Vaswani et al. 2017 (arXiv:1706.03762):
softmax(Q Kᵀ / √d_k) V with −∞ on future positions; general structure after nanoGPT.
LayerNorm sits **before** each sub-layer ("pre-norm", as in GPT-2 / nanoGPT); the 2017 paper put it after.
No dropout.

## Sizes (constants in model.py)

| Name | Value | Meaning |
|---|---|---|
| `N_EMBD` | `32` | numbers per token vector (C) |
| `N_HEAD` | `4` | heads per block |
| `HEAD_SIZE` | `8` | `N_EMBD // N_HEAD`: numbers per query, key, value |
| `N_LAYER` | `2` | blocks |
| `FF_MULT` | `4` | feed-forward hidden size = 128 |
| `BLOCK_SIZE` | `16` | from data.py: longest context |
| `vocab_size` | `30` | from data.py |

Parameter count: **27,742** (`sum(p.numel() for p in model.parameters())`).

## API

| Name | Signature | Notes |
|---|---|---|
| `Head` | `Head(head_size=8, n_embd=32, block_size=16)` | `key`, `query`, `value`: `nn.Linear(n_embd, head_size, bias=False)`; buffer `tril` (block_size × block_size). `weights(x)` → (B, T, T) attention weights (masked, softmaxed; rows sum to 1). `forward(x)` → `weights(x) @ value(x)`, (B, T, head_size). |
| `MultiHead` | `MultiHead(n_head=4, head_size=8, n_embd=32, block_size=16)` | `heads` (ModuleList), outputs concatenated on the last dim, then `proj` = `nn.Linear(n_head*head_size, n_embd)`. (B, T, C) → (B, T, C). |
| `FeedForward` | `FeedForward(n_embd=32)` | `net` = Linear(32, 128), ReLU, Linear(128, 32). |
| `Block` | `Block(n_embd=32, n_head=4, block_size=16)` | `x = x + sa(ln1(x)); x = x + ff(ln2(x))`. Attributes `ln1`, `sa`, `ln2`, `ff`. |
| `TinyGPT` | `TinyGPT(vocab_size=30, n_embd=32, n_head=4, n_layer=2, block_size=16)` | `tok_emb` Embedding(vocab, C), `pos_emb` Embedding(block_size, C), `blocks` (Sequential of Block), `ln_f`, `lm_head` Linear(C, vocab). |
| `TinyGPT.forward` | `model(idx, targets=None)` → `(logits, loss)` | `idx` (B, T) LongTensor, T ≤ 16. `logits` (B, T, vocab_size). `loss` = `F.cross_entropy` mean over all B·T positions, or `None` without targets. |
| `TinyGPT.generate` | `model.generate(idx, max_new_tokens)` → (B, T + max_new_tokens) | Under `torch.no_grad()`. Crops the context to the last `block_size` IDs, softmax of the last position's logits, `torch.multinomial` sample, append. Uses the global RNG. |

## Episode 24's real outputs (for continuity)

    torch.manual_seed(1337)
    model = TinyGPT()
    x, y = get_batch("train")          # x[3] -> '. the milk is in'
    logits, loss = model(x, y)         # logits (4, 16, 30); loss 3.6170
    # -ln(1/30) = 3.4012 (uniform guessing)
    model.generate(torch.zeros((1, 1), dtype=torch.long), 40)
    # -> '\np\nit:hmsp:hseywcycl:.pfaomaxvtp\n\nhnage\n,'  (untrained babble)

## Training note for episode 25 (checked, not filmed)

A quick check (seed 1337, AdamW lr 1e-3, `get_batch("train", batch_size=32)`, 2,000 steps) took about
9 s on CPU. Training loss kept falling while validation loss bottomed out around step 1,000 and then
rose: on this tiny corpus the model starts memorising (episode 23's "Memorising" scene). Episode 25 should
run its own loop and report the numbers it actually gets.
