#!/bin/bash
# Episode 2: rerun everything (cached all-MiniLM-L6-v2 only, HF_HUB_OFFLINE=1; nothing downloaded but packages).
set -e
cd "$(dirname "$0")"
export HF_HUB_OFFLINE=1
UV="uv run --no-project --with sentence-transformers --with scikit-learn --with fairlearn python -I"
python3 -I style02.py > style.out        # writes code/shared/messages_style_ep02.jsonl
$UV fair02.py 2>/dev/null > fair.out     # writes preds02.json
$UV metrics02.py 2>/dev/null > metrics.out
$UV thresh02.py 2>/dev/null > thresh.out
$UV conflict02.py 2>/dev/null > conflict.out
for s in hook split parity odds; do $UV show02.py $s 2>/dev/null > show_$s.out; done
