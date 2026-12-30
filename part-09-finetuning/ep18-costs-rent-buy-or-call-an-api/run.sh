#!/bin/sh
# Episode 18: rerun everything (CPU, cached all-MiniLM-L6-v2 only; nothing downloaded but packages).
# Every price in cost18.py is MADE UP. Check providers' pricing pages for real prices.
set -e
cd "$(dirname "$0")"
export HF_HUB_OFFLINE=1
UV="uv run --no-project --with torch --with transformers --with peft --with scikit-learn python -I"
$UV router18.py                 # episode 5's LoRA router, merged, saved to router18/ (about 91 MB, not kept)
$UV bench18.py                  # measured throughput → bench18.json (local, one machine)
$UV tok18.py > tok.out          # prompt length with a stand-in tokenizer
python3 -I cost18.py > cost.out # the calculator: API vs rent vs buy, hidden costs, break-even
python3 -I replay18.py > replay.out
