#!/bin/sh
# Episode 10: fit four routers, score them, cross-validate, print every on-screen output. Local only, cached MiniLM.
set -e
cd "$(dirname "$0")"
export HF_HUB_OFFLINE=1
UV="uv run --no-project --with torch --with transformers --with peft --with sentence-transformers --with scikit-learn python -I"
$UV run10.py 2>&1 | grep -E "test|Error"            # writes preds.json (about 15 s)
$UV report10.py > report.out
$UV cv10.py 2>&1 | grep -E "repeat|mean|minutes" > cv.out   # writes cv.json (about 5 min)
for c in test counts matrix boot cv hard misses regress broke; do echo "== $c"; $UV show10.py $c; done > show.out
for s in te hard; do echo "== report lora $s"; $UV show10.py report lora $s; done >> show.out
$UV replay.py > replay.out 2>&1
