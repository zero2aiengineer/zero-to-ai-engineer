#!/bin/sh
# Reruns everything for Evals #19 (no API calls, no keys). Needs uv; pandas is fetched by uv.
set -e
cd "$(dirname "$0")"
python3 -I make_results.py                     # rebuilds results_ep19.csv (example verdicts)
cmp results_ep19.csv ../shared/results_ep19.csv && echo "matches shared copy"
uv run --no-project --with pandas python -I slices.py > slices.out
uv run --no-project --with pandas python -I replay.py > replay.out
cat slices.out
