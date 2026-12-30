#!/bin/sh
# Episode 17: replay every REPL scene and the whole script on the shared
# example results (results_ep17.json, hand-written, not from a model).
# Standard library only; no API, no key.
cd "$(dirname "$0")"
cp ../shared/results_ep17.json .
U="uv run --no-project python -I"
$U replay.py > replay.out
cat replay.out
echo "===== whole.py"
$U whole.py
