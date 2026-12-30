#!/bin/sh
# Copies the shared Bookshop Helper files beside this code, then runs the REPL replay and the eval.
# No API, no key, no network.
set -e
cp ../shared/cases.jsonl ../shared/replies_v1.json .
uv run --no-project python -I replay.py > replay.out
for v in replies_v1.json replies_v2.json; do echo "\$ python eval.py $v"; uv run --no-project python -I eval.py $v; done > eval.out
cat eval.out
