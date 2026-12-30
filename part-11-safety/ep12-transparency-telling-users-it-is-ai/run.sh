#!/bin/sh
# Safe AI #12: replay every REPL line on screen (and the pytest runs).
# Local only: no model, no API, no key. One local server on 127.0.0.1:8212,
# started and shut down inside the replay. Education, not legal advice.
cd "$(dirname "$0")"
unset ANTHROPIC_API_KEY
lsof -ti tcp:8212 >/dev/null && { echo "port 8212 busy"; exit 1; }
rm -f cover.png copy.png chat_ui.png chat_ui.html
uv run --no-project --with pillow==12.0.0 --with pytest==9.2.0 python -I -B -u replay.py "$@" > "${OUT:-replay.out}" 2>&1
