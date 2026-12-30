#!/bin/sh
# Copies the shared Bookshop Helper files beside this code, then runs everything shown in Evals #10.
# No API, no key, no network.
set -e
cp ../shared/cases.jsonl ../shared/replies_v1.json .
uv run --no-project python -I replay.py > replay.out
for v in replies_v1.json replies_v2.json; do echo "\$ python checks.py $v"; uv run --no-project python -I checks.py $v; done > checks.out
uv run --no-project --with scipy python -I stats.py > stats.out
cat replay.out checks.out stats.out
