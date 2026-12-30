#!/bin/sh
# Fine-tuning #9: distillation. Teacher cross-encoder/ms-marco-MiniLM-L6-v2, students: 2 of its layers (built here)
# and cross-encoder/ms-marco-MiniLM-L2-v2. Cached models only. CPU, seeded. Runs one after another. Local, one machine.
# Checkpoints go to ./ckpt (about 325 MB). questions.json: 120 made-up help questions (6 per page), written for this episode.
set -e
cd "$(dirname "$0")"
export HF_HUB_OFFLINE=1
RUN="uv run -q --no-project --with torch==2.16.0 --with transformers==5.27.1 --with scikit-learn==1.10.0 --with scipy==1.18.1 --with safetensors python -I"
: > results.jsonl
$RUN distil.py teacher 2>/dev/null >> results.jsonl
$RUN distil.py cut01 mse0 10 1e-4 2>/dev/null >> results.jsonl
$RUN distil.py cut01 kl 10 1e-4 2>/dev/null >> results.jsonl
$RUN distil.py cut01 mse 10 1e-4 2>/dev/null >> results.jsonl
$RUN distil.py l2 mse0 6 5e-5 2>/dev/null >> results.jsonl
$RUN bench.py 2>/dev/null | tee bench.out
$RUN show.py 2>/dev/null | tee show.out
for w in transfer before train agree right cost l2; do echo "== $w"; python3 -I report.py $w; done | tee report.out
