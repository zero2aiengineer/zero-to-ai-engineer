#!/bin/sh
# Capstone #7: run the project's plan checks (rebuilds plan/evalset.jsonl, writes plan/budget.md and
# results/), then replay every REPL line on screen. No model, no API, no key, no network.
cd "$(dirname "$0")"
../project3/run.sh > project3-run.out 2>&1
HF_HUB_OFFLINE=1 uv run --no-project --with pyyaml==6.0.2 --with jsonschema==4.23.0 \
  --with tokenizers==0.21.1 python -I -B -u replay.py "$@" > "${OUT:-replay.out}" 2>&1
