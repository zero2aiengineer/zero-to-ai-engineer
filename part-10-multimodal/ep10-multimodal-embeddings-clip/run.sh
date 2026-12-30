#!/bin/sh
# Toy CLIP (toy, not a real model): train on 300 drawn pairs, replay every REPL line (toy and real CLIP), run whole.py,
# print the real CLIP facts (facts.py), draw the film's pictures.
# Needs the cached sentence-transformers/all-MiniLM-L6-v2 and openai/clip-vit-base-patch32 (HF_HUB_OFFLINE=1);
# downloads no weights, images or data (only Python packages).
cd "$(dirname "$0")"
export HF_HUB_OFFLINE=1
U="uv run --no-project --python 3.12 --with torch --with sentence-transformers --with transformers --with pillow --with numpy --with matplotlib python -I"
Q='Warning\|Loading weights\|Could not reach the Hub'
$U train.py 2>&1 | grep -v "$Q"
$U train.py 14 2>&1 | grep -v "$Q"
$U replay.py 2>&1 | grep -v "$Q" > replay.out
echo "===== facts.py (real CLIP)"
$U facts.py 2>&1 | grep -v "$Q"
echo "===== whole.py"
$U whole.py 2>&1 | grep -v "$Q"
$U images.py 2>&1 | grep -v "$Q" | tail -9
