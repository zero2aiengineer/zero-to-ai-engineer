#!/bin/sh
# Capstone #1: run the project's plan checks (writes plan/budget.md, results/baseline.json),
# then replay every REPL line on screen. No model, no API, no key, no network.
cd "$(dirname "$0")"
../project1/run.sh > project1-run.out 2>&1
HF_HUB_OFFLINE=1 uv run --no-project --with pyyaml==6.0.2 --with rank-bm25==0.2.2 \
  --with tokenizers==0.21.1 python -I -B -u replay.py "$@" > "${OUT:-replay.out}" 2>&1
