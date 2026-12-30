#!/bin/sh
# Episode 11: rerun everything (CPU, cached all-MiniLM-L6-v2 only; nothing downloaded but packages).
set -e
cd "$(dirname "$0")"
export HF_HUB_OFFLINE=1
UV="uv run --no-project --with torch --with torchao --with transformers --with peft --with scikit-learn --with bitsandbytes --with accelerate python -I"
$UV router11.py                       # episode 5's LoRA router, merged, saved to router_fp32/ (90.9 MB, not kept)
$UV formats11.py > formats.out; $UV formats11.py --value >> formats.out
$UV eval11.py > eval_run2.out         # writes eval.json, eval_preds.json
$UV sweep11.py > sweep.out            # writes sweep.json, acts.json, wstats.json
for c in hook table speed sweep row zeros acts bnb; do python3 -I show11.py $c; done > show.out
$UV replay.py > replay.out
