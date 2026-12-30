#!/bin/sh
# Safe AI #10: replay every REPL line on screen (NIST AI RMF risk register).
# No model, no API, no key, no network. Writes register.md beside this file.
cd "$(dirname "$0")"
uv run --no-project --with pyyaml==6.0.2 python -I -B -u replay.py "$@" > "${OUT:-replay.out}" 2>&1
