#!/bin/sh
# Runs the Evals #11 code. Needs uv (or Python 3.12 with scikit-learn); no API key, no network.
# Shared data (cases.jsonl, replies_ep11.json, labels_ep11.json) comes from ../shared.
set -e
cd "$(dirname "$0")"
cp ../shared/cases.jsonl ../shared/replies_ep11.json ../shared/labels_ep11.json .
PY="uv run --no-project --with scikit-learn python -I"
$PY -c "import sys; sys.path.insert(0, '.'); import runpy; runpy.run_path('cm.py')"
echo ---
$PY -c "import sys; sys.path.insert(0, '.'); import runpy; runpy.run_path('better.py')"
echo ---
$PY repl.py
rm cases.jsonl replies_ep11.json labels_ep11.json
