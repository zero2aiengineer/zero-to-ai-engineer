#!/bin/sh
# Replays every on-screen line, then trains the router at ranks 1, 4, 8 and 16. Local only, cached MiniLM.
set -e
cd "$(dirname "$0")"
export HF_HUB_OFFLINE=1
UV="uv run --no-project --with torch --with transformers --with peft --with scikit-learn python -I"
rm -rf router-lora
$UV replay.py 2>&1 | grep -v -E "Loading weights|UserWarning|warnings.warn|^\s*$" > replay.out
: > ranks.out
for r in 1 4 8 16; do $UV ranks.py $r 2>&1 | grep -E "^(rank|trainable|step0|losses|acc)" >> ranks.out; done
