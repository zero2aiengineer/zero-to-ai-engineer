#!/bin/sh
# Runs the Evals #1 code. Needs Python 3.12; no API key, no network.
# The shared Bookshop Helper data lives in ../shared (cases.jsonl, replies_v1.json).
# replies_v2.json here is a hand-written set of example replies "after a prompt change" for this episode.
set -e
cd "$(dirname "$0")"
cp ../shared/cases.jsonl ../shared/replies_v1.json .
python3 -I eval.py replies_v1.json
python3 -I eval.py replies_v2.json
python3 -I repl.py
python3 -I repl2.py
rm cases.jsonl replies_v1.json
