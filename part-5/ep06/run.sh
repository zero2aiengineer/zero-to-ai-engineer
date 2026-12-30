#!/bin/sh
# Runs the Evals #6 code. Needs Python 3.12; no API key, no network.
# Shared data (cases.jsonl, replies_v1.json) comes from ../shared.
# replies_fixed.json: hand-written example replies "after a prompt fix" for this episode.
set -e
cd "$(dirname "$0")"
cp ../shared/cases.jsonl ../shared/replies_v1.json .
python3 -I easy.py replies_v1.json
python3 -I success.py replies_v1.json
python3 -I success.py replies_fixed.json
python3 -I repl.py
rm cases.jsonl replies_v1.json
