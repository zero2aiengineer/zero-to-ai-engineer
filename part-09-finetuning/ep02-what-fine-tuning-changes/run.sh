#!/bin/sh
# Part 9 ep02: fine-tune all-MiniLM-L6-v2 + a new head as the Bookshop Helper router.
# Local CPU, seeded; uses only the cached model (HF_HUB_OFFLINE=1 is set in router.py). No API, no downloads of weights.
# Python 3.12.11, torch 2.16.0, transformers 5.27.1 at the time of the run.
cd "$(dirname "$0")"
uv run --no-project --with torch --with transformers python -I data.py
uv run --no-project --with torch --with transformers python -I replay.py 2>&1 | grep -v "Warning\|Loading weights" > replay.out
cat replay.out
