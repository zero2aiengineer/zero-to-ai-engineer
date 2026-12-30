#!/bin/sh
# Safe AI #8: replay every REPL line on screen. No model, no API, no key, no network.
# Rebuild the shared chats/logs first with: python3 -I make_data.py
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY
uv run --no-project python -I -B -u replay.py "$@" > "${OUT:-replay.out}" 2>&1
rm -rf work
