#!/bin/sh
# Part 9 ep07: fine-tune all-MiniLM-L6-v2 as the Bookshop Helper router with Hugging Face Datasets + Trainer.
# Local CPU, seeded; cached model only (HF_HUB_OFFLINE=1 is set in replay.py). No API, no downloads of weights.
# Python 3.12.11, torch 2.16.0, transformers 5.27.1, datasets 5.2.0, accelerate 1.16.0, scikit-learn 1.10.0 at the time of the run.
# replay_unseeded.out is the same replay.py with the set_seed(9) line removed (kept to show why the seed matters).
# Writes runs/ (checkpoints) and router-model/ (about 91 MB) beside this file; neither is kept in the repo.
cd "$(dirname "$0")"
UV="uv run --no-project --with torch --with transformers --with datasets --with accelerate --with scikit-learn"
$UV python -I prep.py                     # train.jsonl 110, validation.jsonl 16, test.jsonl 54 (data.py is the same as ep02's)
$UV python -I replay.py > replay.out 2>&1
cat replay.out
