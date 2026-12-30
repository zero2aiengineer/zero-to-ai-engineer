#!/bin/sh
# Episode 7: replay every REPL scene and the whole script.
# Data: outputs_50.json (50 hand-written example replies), notes_50.json (one
# note per failure), groups_50.json (group names chosen after reading the notes),
# outputs_50_v2.json and notes_50_v2.json (example replies after the fix).
# No API calls, no key needed.
cd "$(dirname "$0")"
python3 -I replay.py
python3 -I whole.py
