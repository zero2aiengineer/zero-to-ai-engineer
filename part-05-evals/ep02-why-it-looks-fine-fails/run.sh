#!/bin/sh
# Episode 2: replay every REPL scene and the whole program.
# Uses the shared Bookshop Helper cases and v1 replies plus this episode's
# example replies (replies_v2.json, replies_v3.json, runs_c09_v1.json).
# No API calls, no key needed.
cd "$(dirname "$0")"
cp ../shared/cases.jsonl ../shared/policy.md ../shared/replies_v1.json .
python3 -I replay.py
python3 -I whole.py
rm -f cases.jsonl policy.md replies_v1.json
