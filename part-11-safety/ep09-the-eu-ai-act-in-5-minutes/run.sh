#!/bin/sh
# Safe AI #9: replay every REPL line shown on screen. Local only: no server,
# no network, no API key, no model. Education, not legal advice.
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY
uv run --no-project python -I -B -u replay.py "$@" > "${OUT:-replay.out}" 2>&1
