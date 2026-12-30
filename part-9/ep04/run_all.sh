#!/bin/sh
# Fine-tuning #4: full fine-tuning vs head only vs Houlsby-style adapters, on the Bookshop Helper router.
# Every run in its own process, so peak memory is per method. CPU, seeded. Local, one machine.
# Cached model only (HF_HUB_OFFLINE=1): sentence-transformers/all-MiniLM-L6-v2. Checkpoints go to ./ckpt (about 365 MB).
set -e
cd "$(dirname "$0")"
export HF_HUB_OFFLINE=1
RUN="uv run -q --no-project --with torch==2.16.0 --with transformers==5.27.1 --with scikit-learn==1.10.0 --with safetensors python -I"
: > results.jsonl
for t in route lookup; do for m in head adapter full; do $RUN train.py $m $t 2>/dev/null >> results.jsonl; done; done
for f in 1 2 3 4; do for m in head adapter full; do OUT=ckpt_fold $RUN train.py $m route $f 2>/dev/null >> results.jsonl; done; done
rm -rf ckpt_fold
for a in full head adapter table; do $RUN show.py $a; done
$RUN count.py
$RUN swap.py 2>/dev/null | tee swap.out
